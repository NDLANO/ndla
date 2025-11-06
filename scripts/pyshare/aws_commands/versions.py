import datetime
import re
import subprocess
from argparse import ArgumentParser
from typing import Any

import tabulate
from termcolor import colored

from .. import ndla_settings as settings
from ..command import Command
from ..ecr import ECR
from ..kubectl import Kubectl
from ..ndla_utils import (
    fail_with_message,
    sanitize_docker_tag,
    warning_message,
)


class VersionsCommand(Command):
    @staticmethod
    def help() -> str:
        return "List deployment image versions in the cluster"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument(
            "-r",
            "--release-date",
            help="Only used for {prog} versions <env>. This takes precedence over '-w'.".format(
                prog=parser.prog
            ),
            action="store_false",
        )
        parser.add_argument(
            "-n",
            "--namespace",
            default="default",
            help="Namespace to inspect. Use 'all' to include every namespace.",
        )

    def start(self) -> None:  # pragma: no cover - CLI integration
        kubectl = Kubectl(self.args.env)
        namespace_arg = getattr(self.args, "namespace", "default") or "default"
        namespace_arg = namespace_arg.strip()
        all_namespaces = namespace_arg.lower() == "all"
        namespace_filter = None if all_namespaces else namespace_arg

        try:
            deployments = kubectl.list_deployments(
                namespace=namespace_filter,
                all_namespaces=all_namespaces,
            )
        except Exception as exc:  # pragma: no cover - defensive
            if isinstance(exc, subprocess.CalledProcessError):
                kubectl.fail_from_kubectl(exc)
                return
            fail_with_message(str(exc))
            return

        component_names = {
            name
            for name in (
                _extract_component_name(deployment) for deployment in deployments
            )
            if name and name != "unknown"
        }

        latest_versions = _get_latest_component_versions(component_names)

        headers = [
            "#",
            "COMPONENT_NAME",
            "NAMESPACE",
            "REVISION",
            "READY",
            "IMAGE_VERSION",
            "UPDATED",
        ]

        _print_legend()

        rows = []
        for deployment in deployments:
            metadata = deployment.get("metadata", {})
            spec = deployment.get("spec", {})
            labels = metadata.get("labels", {})
            annotations = metadata.get("annotations", {})
            status = deployment.get("status", {})

            component_name = _extract_component_name(deployment)

            namespace = metadata.get("namespace", "default")
            revision = annotations.get("deployment.kubernetes.io/revision", "?")

            conditions = status.get("conditions", [])

            image_version, plain_image_version = _get_primary_image_version(spec)
            latest_version = latest_versions.get(component_name)
            if latest_version:
                if latest_version == plain_image_version:
                    image_version = colored(image_version, "green")
                else:
                    image_version = colored(image_version, "yellow")

            ready = _format_ready(status, spec)
            updated = _format_deployment_timestamp(metadata, conditions)

            rows.append(
                {
                    "component_name": component_name,
                    "namespace": namespace,
                    "revision": revision,
                    "ready": ready,
                    "image_version": image_version,
                    "updated": updated,
                }
            )

        rows.sort(key=lambda row: row["component_name"])

        formatted_rows = [
            [
                idx,
                row["component_name"],
                row["namespace"],
                row["revision"],
                row["ready"],
                row["image_version"],
                row["updated"],
            ]
            for idx, row in enumerate(rows)
        ]

        formatted_string = tabulate.tabulate(formatted_rows, headers, tablefmt="plain")
        print(formatted_string)


def _print_legend() -> None:
    legend_rows = [
        colored("Green: Latest version", "green"),
        colored("Yellow: Not latest version", "yellow"),
    ]
    print("Legend:")
    for row in legend_rows:
        print(f"\t{row}")
    print("")


def _get_primary_image_version(spec: dict[str, Any]) -> tuple[str, str]:
    containers = spec.get("template", {}).get("spec", {}).get("containers", []) or []
    if not containers:
        return "", ""

    primary_container = containers[0]
    image = primary_container.get("image", "")
    version = _extract_image_version(image)
    return version, version


def _extract_image_version(image: str) -> str:
    if not image:
        return ""

    if "@" in image:
        image = image.split("@", 1)[0]

    if ":" in image:
        return image.rsplit(":", 1)[1]

    return image


def _format_deployment_timestamp(
    metadata: dict[str, Any], conditions: list[dict[str, Any]]
) -> str:
    timestamps: list[str] = []

    for condition in conditions:
        ts = condition.get("lastUpdateTime") or condition.get("lastTransitionTime")
        if ts:
            timestamps.append(ts)

    if not timestamps:
        creation_ts = metadata.get("creationTimestamp")
        if creation_ts:
            timestamps.append(creation_ts)

    if not timestamps:
        return ""

    latest_ts = max(timestamps)
    try:
        dt = datetime.datetime.fromisoformat(latest_ts.replace("Z", "+00:00"))
        local_dt = dt.astimezone()
        return local_dt.strftime("%Y-%m-%d %H:%M:%S.%f %z %Z").strip()
    except ValueError:
        return latest_ts


def _get_latest_component_versions(components: set[str]) -> dict[str, str]:
    if not components:
        return {}

    ecr = ECR()
    master_tag = sanitize_docker_tag("master")
    latest_versions: dict[str, str] = {}

    for component in components:
        repository = f"ndla/{component}"
        try:
            images = ecr.get_images(repository)
        except Exception as exc:  # pragma: no cover - defensive
            warning_message(f"Failed to fetch image info for {component}: {exc}")
            continue

        images.sort(
            key=lambda image: image.get("imagePushedAt")
            or datetime.datetime.min.replace(tzinfo=datetime.timezone.utc),
            reverse=True,
        )

        for image in images:
            tags = image.get("imageTags", []) or []
            if master_tag not in tags:
                continue

            primary_tag = _primary_tag(tags)
            if not primary_tag:
                continue

            latest_versions[component] = primary_tag
            break

    return latest_versions


def _format_ready(status: dict[str, Any], spec: dict[str, Any]) -> str:
    ready = status.get("readyReplicas")
    available = status.get("availableReplicas")
    desired = spec.get("replicas") or status.get("replicas")

    if desired is None:
        desired = 0
    if ready is None:
        ready = available if available is not None else status.get("updatedReplicas")
    if ready is None:
        ready = 0

    return f"{ready}/{desired}"


_COMMIT_TAG_PATTERN = re.compile(r"^[0-9a-f]{7}$")


def _primary_tag(tags: list[str]) -> str:
    if not tags:
        return ""

    master_tag = sanitize_docker_tag("master")

    for tag in tags:
        if _COMMIT_TAG_PATTERN.fullmatch(tag):
            return tag

    for tag in tags:
        if tag not in {master_tag, settings.latest_tag, ""}:
            return tag

    return tags[0]


def _extract_component_name(deployment: dict[str, Any]) -> str:
    metadata = deployment.get("metadata", {}) or {}
    labels = metadata.get("labels", {}) or {}

    return (
        labels.get("component")
        or labels.get("app.kubernetes.io/name")
        or metadata.get("name")
        or "unknown"
    )
