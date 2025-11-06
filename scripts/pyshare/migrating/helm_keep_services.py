# TODO: Delete this script after migrating to terraform deployments
import argparse
import base64
import binascii
import gzip
import json
from argparse import Namespace
from subprocess import PIPE
from typing import Any, Iterable, List, Set

from ruamel import yaml

from ..command import Command
from ..helm import Helm
from ..kubectl import Kubectl
from ..ndla_utils import (
    confirm,
    fail_with_message,
    get_all_chart_components,
    info_message,
    milestone_message,
    warning_message,
)


KEEP_ANNOTATION_KEY = "helm.sh/resource-policy"
KEEP_ANNOTATION_VALUE = "keep"


class KeepHelmServices(Command):
    @staticmethod
    def help() -> str:
        return (
            "Add keep annotations so Helm will not delete services when uninstalling."
        )

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.environment: str = self.args.environment
        self.kubectl = Kubectl(self.environment)
        self.helm = Helm(self.environment)

    def start(self) -> None:
        components = self._resolve_components()
        if not components:
            fail_with_message("No components selected. Use '--component' or '--all'.")

        if not self.args.yes:
            components_str = ", ".join(components)
            if not confirm(
                f"Add keep annotations for components [{components_str}] in environment '{self.environment}'?",
                default=False,
            ):
                info_message("Aborting without making changes.")
                return

        for component in components:
            info_message(
                f"Processing component '{component}' in environment '{self.environment}'",
                bold=True,
            )
            releases = self.helm.get_release(component)
            if not releases:
                warning_message(
                    f"Did not find an installed release of component '{component}'. Skipping."
                )
                continue

            for release in releases:
                namespace = release.get("namespace") or "default"
                release_name = release.get("name")
                revision_value = release.get("revision")
                if not isinstance(release_name, str) or revision_value is None:
                    warning_message(
                        f"Release entry for component '{component}' is missing name or revision. Skipping."
                    )
                    continue
                revision = str(revision_value)
                milestone_message(
                    f"Annotating release '{release_name}' (namespace '{namespace}', revision {revision})."
                )

                services = self._annotate_services(namespace, component)
                if services:
                    service_list = ", ".join(sorted(services))
                    info_message(
                        f"Ensured keep annotation on services [{service_list}] in namespace '{namespace}'."
                    )
                else:
                    warning_message(
                        f"No services found with label component={component} in namespace '{namespace}'."
                    )

                self._annotate_release_secret(
                    namespace, release_name, revision, services
                )

    def _resolve_components(self) -> list[str]:
        selected: list[str] = []

        all_components = get_all_chart_components()
        if self.args.all:
            selected = sorted(all_components)
        else:
            provided = self.args.component or []
            if not provided:
                return []

            invalid = [c for c in provided if c not in all_components]
            if invalid:
                fail_with_message(
                    f"Unknown components: {', '.join(sorted(invalid))}. "
                    "Available components are stored in config/charts/."
                )

            seen: dict[str, None] = {}
            for component in provided:
                if component not in seen:
                    seen[component] = None
            selected = list(seen.keys())

        return selected

    def _annotate_services(self, namespace: str, component: str) -> Set[str]:
        cmd = self.kubectl._build_command(
            f"get service -n {namespace} -l component={component} -o json"
        )
        proc = self.kubectl._execute_command(cmd, stdout=PIPE, stderr=PIPE)
        stdout, stderr = proc.communicate()
        if proc.returncode != 0:
            warning_message(
                f"Failed to list services for component '{component}' in namespace '{namespace}': "
                f"{stdout.decode('utf-8', 'ignore')}{stderr.decode('utf-8', 'ignore')}"
            )
            return set()

        try:
            services_obj = json.loads(stdout or "{}")
        except json.JSONDecodeError:
            warning_message(
                f"Could not parse service list for component '{component}' in namespace '{namespace}'."
            )
            return set()

        service_names: Set[str] = set()
        for item in services_obj.get("items", []):
            metadata = item.get("metadata", {})
            service_name = metadata.get("name")
            if not service_name:
                continue

            annotations = metadata.get("annotations", {})
            already_set = annotations.get(KEEP_ANNOTATION_KEY) == KEEP_ANNOTATION_VALUE
            if already_set:
                info_message(
                    f"Service '{service_name}' already has keep annotation. Skipping patch."
                )
                service_names.add(service_name)
                continue

            patch_body = {
                "metadata": {
                    "annotations": {
                        KEEP_ANNOTATION_KEY: KEEP_ANNOTATION_VALUE,
                    }
                }
            }
            patch_cmd = (
                f"patch service {service_name} -n {namespace} --type merge "
                f"-p '{json.dumps(patch_body)}'"
            )
            if self.kubectl.execute_raw(patch_cmd):
                milestone_message(f"Added keep annotation to service '{service_name}'.")
                service_names.add(service_name)
            else:
                warning_message(
                    f"Failed to annotate service '{service_name}' with keep policy."
                )

        return service_names

    def _annotate_release_secret(
        self,
        namespace: str,
        release_name: str,
        revision: str,
        service_names: Iterable[str],
    ) -> None:
        secret_name = f"sh.helm.release.v1.{release_name}.v{revision}"
        cmd = self.kubectl._build_command(
            f"get secret {secret_name} -n {namespace} -o json"
        )
        proc = self.kubectl._execute_command(cmd, stdout=PIPE, stderr=PIPE)
        stdout, stderr = proc.communicate()
        if proc.returncode != 0:
            warning_message(
                f"Failed to fetch release secret '{secret_name}': "
                f"{stdout.decode('utf-8', 'ignore')}{stderr.decode('utf-8', 'ignore')}"
            )
            return

        try:
            secret_obj = json.loads(stdout or "{}")
        except json.JSONDecodeError:
            warning_message(
                f"Could not parse secret '{secret_name}' from namespace '{namespace}'."
            )
            return

        encoded_release = (secret_obj.get("data", {}) or {}).get("release")
        if not encoded_release:
            warning_message(
                f"Secret '{secret_name}' does not contain release data. Skipping."
            )
            return

        decode_result = self._decode_release_payload(encoded_release, secret_name)
        if not decode_result:
            return
        release_payload, encoding_pipeline = decode_result

        manifest = release_payload.get("manifest")
        if not manifest:
            warning_message(
                f"Release secret '{secret_name}' does not contain a manifest. Skipping."
            )
            return

        target_names = set(service_names)
        modified_manifest = False
        rendered_docs: list[str] = []

        for doc in yaml.safe_load_all(manifest):
            if not isinstance(doc, dict):
                if doc is not None:
                    rendered_docs.append(yaml.safe_dump(doc, sort_keys=False).strip())
                continue

            kind = doc.get("kind")
            metadata = doc.setdefault("metadata", {})
            name = metadata.get("name")

            if kind == "Service" and (
                not target_names or (name and name in target_names)
            ):
                annotations = metadata.setdefault("annotations", {})
                if annotations.get(KEEP_ANNOTATION_KEY) != KEEP_ANNOTATION_VALUE:
                    annotations[KEEP_ANNOTATION_KEY] = KEEP_ANNOTATION_VALUE
                    modified_manifest = True

            rendered_docs.append(yaml.safe_dump(doc, default_flow_style=False).strip())

        if not modified_manifest:
            info_message(
                f"Manifest in secret '{secret_name}' already contains keep annotation for relevant services."
            )

        new_manifest = "\n---\n".join(filter(None, rendered_docs))
        if new_manifest and not new_manifest.endswith("\n"):
            new_manifest += "\n"

        if modified_manifest:
            release_payload["manifest"] = new_manifest

        secret_annotations = secret_obj.get("metadata", {}).get("annotations", {}) or {}
        metadata_requires_update = (
            secret_annotations.get(KEEP_ANNOTATION_KEY) != KEEP_ANNOTATION_VALUE
        )

        if not modified_manifest and not metadata_requires_update:
            return

        if modified_manifest:
            encoded_release = self._encode_release_payload(
                release_payload, encoding_pipeline
            )

        patch_payload = {"data": {"release": encoded_release}}
        if metadata_requires_update:
            patch_payload["metadata"] = {
                "annotations": {KEEP_ANNOTATION_KEY: KEEP_ANNOTATION_VALUE}
            }

        patch_cmd = (
            f"patch secret {secret_name} -n {namespace} --type merge "
            f"-p '{json.dumps(patch_payload)}'"
        )

        if self.kubectl.execute_raw(patch_cmd):
            milestone_message(
                f"Updated release secret '{secret_name}' with keep annotation."
            )
        else:
            warning_message(f"Failed to update release secret '{secret_name}'.")

    def _decode_release_payload(
        self, encoded_release: str, secret_name: str
    ) -> tuple[dict[Any, Any], List[str]] | None:
        pipelines: list[list[str]] = [
            ["base64", "gzip"],
            ["base64"],
            ["base64", "base64", "gzip"],
            ["base64", "base64"],
        ]

        for pipeline in pipelines:
            data: Any = encoded_release
            try:
                for step in pipeline:
                    if step == "base64":
                        if isinstance(data, str):
                            data_bytes = data.encode("utf-8")
                        else:
                            data_bytes = data
                        data = base64.b64decode(data_bytes)
                    elif step == "gzip":
                        if not isinstance(data, (bytes, bytearray)):
                            raise TypeError("Expected bytes before gzip step")
                        data = gzip.decompress(data)
                    else:
                        raise ValueError(f"Unsupported decoding step '{step}'")

                if not isinstance(data, (bytes, bytearray)):
                    raise TypeError("Decoded data is not bytes")
                json_text = data.decode("utf-8")
                payload = json.loads(json_text)
                return payload, pipeline
            except (
                binascii.Error,
                ValueError,
                TypeError,
                OSError,
                gzip.BadGzipFile,
                UnicodeDecodeError,
                json.JSONDecodeError,
            ):
                continue

        warning_message(
            f"Failed to decode release payload for secret '{secret_name}'. Skipping."
        )
        return None

    def _encode_release_payload(
        self, payload: dict[Any, Any], pipeline: List[str]
    ) -> str:
        json_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        data: bytes = json_bytes
        for step in reversed(pipeline):
            if step == "gzip":
                data = gzip.compress(data)
            elif step == "base64":
                data = base64.b64encode(data)
            else:
                raise ValueError(f"Unsupported encoding step '{step}'")
        return data.decode("utf-8")

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = KeepHelmServices.help()
        parser.add_argument(
            "environment",
            help="Kubernetes context/environment to operate on.",
        )
        parser.add_argument(
            "-c",
            "--component",
            action="append",
            help="Component/chart name to annotate. Can be specified multiple times.",
        )
        parser.add_argument(
            "--all",
            action="store_true",
            help="Annotate services for all charts under config/charts/.",
        )
        parser.add_argument(
            "--yes",
            "-y",
            action="store_true",
            help="Run without interactive confirmation.",
        )
