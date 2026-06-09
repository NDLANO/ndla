from __future__ import annotations

import json
import subprocess
import sys
from argparse import ArgumentParser, Namespace
from collections import OrderedDict
from typing import Any, Dict, cast

from ..command import Command


class ExportComponentImages(Command):
    """Emit deployment and cronjob images for an environment as JSON."""

    @staticmethod
    def help() -> str:
        return "Output current component images (deployments + cronjobs) as JSON."

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = ExportComponentImages.help()
        parser.add_argument(
            "environment",
            help="Environment/context to read running Kubernetes resources from.",
        )
        parser.add_argument(
            "--namespace",
            default="default",
            help="Kubernetes namespace to inspect (default: %(default)s).",
        )

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.environment: str = self.args.environment
        self.namespace: str = self.args.namespace

    def start(self) -> None:
        if self.environment == "local":
            self.environment = "k3d-ndlalocal"

        try:
            deployments = self._kubectl_get("deployments")
            cronjobs = self._kubectl_get("cronjobs")
        except subprocess.CalledProcessError as exc:
            stderr = exc.stderr if exc.stderr else exc.output
            if stderr:
                sys.stderr.write(stderr)
            sys.exit(exc.returncode or 1)

        images: OrderedDict[str, str] = OrderedDict()
        images.update(self._extract_from_deployments(deployments))

        cronjob_images = self._extract_from_cronjobs(cronjobs)
        for component, image in cronjob_images.items():
            if component not in images:
                images[component] = image
            elif images[component] != image:
                sys.stderr.write(
                    f"Warning: component '{component}' has differing deployment ({images[component]}) "
                    f"and cronjob ({image}) images. Keeping deployment image.\n"
                )

        sorted_images = OrderedDict(sorted(images.items()))

        if not sorted_images:
            sys.stderr.write(
                "Warning: No images discovered. Did you target the correct namespace/environment?\n"
            )

        json.dump(dict(sorted_images), sys.stdout)

    def _kubectl_get(self, kind: str) -> Dict[str, Any]:
        cmd = [
            "kubectl",
            "--context",
            self.environment,
            "get",
            kind,
            "-n",
            self.namespace,
            "-o",
            "json",
        ]
        completed = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True,
        )
        return cast(Dict[str, Any], json.loads(completed.stdout))

    def _extract_from_deployments(
        self, payload: Dict[str, Any]
    ) -> OrderedDict[str, str]:
        images: OrderedDict[str, str] = OrderedDict()
        for item in payload.get("items", []):
            component = self._component_name(item)
            image = self._first_container_image(
                item.get("spec", {})
                .get("template", {})
                .get("spec", {})
                .get("containers", [])
            )
            if component and image:
                images[component] = image
        return images

    def _extract_from_cronjobs(self, payload: Dict[str, Any]) -> OrderedDict[str, str]:
        images: OrderedDict[str, str] = OrderedDict()
        for item in payload.get("items", []):
            component = self._component_name(item)
            template = (
                item.get("spec", {})
                .get("jobTemplate", {})
                .get("spec", {})
                .get("template", {})
                .get("spec", {})
            )
            image = self._first_container_image(template.get("containers", []))
            if component and image:
                images[component] = image
        return images

    @staticmethod
    def _component_name(item: Dict[str, Any]) -> str | None:
        metadata = item.get("metadata", {})
        labels: Dict[str, Any] = metadata.get("labels", {}) or {}

        component = labels.get("component")
        if not component:
            annotations: Dict[str, Any] = metadata.get("annotations", {}) or {}
            release = annotations.get("meta.helm.sh/release-name")
            if release:
                component = ExportComponentImages._strip_numeric_suffix(release)
            else:
                component = ExportComponentImages._strip_numeric_suffix(
                    metadata.get("name", "")
                )
        else:
            component = ExportComponentImages._strip_numeric_suffix(component)
        return component or None

    @staticmethod
    def _first_container_image(containers: list[Any]) -> str | None:
        if not containers:
            return None
        container: Dict[str, Any] = containers[0] or {}
        return container.get("image")

    @staticmethod
    def _strip_numeric_suffix(name: str | None) -> str | None:
        if not name:
            return None
        parts = name.split("-")
        if parts and parts[-1].isdigit():
            parts = parts[:-1]
        return "-".join(parts) if parts else name
