import datetime
import subprocess
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Any

import tabulate
from termcolor import colored

from .. import ndla_settings as settings
from ..command import Command
from ..docker_tags import COMMIT_TAG_PATTERN, short_tag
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
            "-n",
            "--namespace",
            default="default",
            help="Namespace to inspect. Use 'all' to include every namespace.",
        )
        parser.add_argument(
            "-s",
            "--skip-colors",
            action="store_true",
            help="Skip colored output for image versions to speed up the command.",
        )

    def start(self) -> None:
        kubectl = Kubectl(self.args.env)
        namespace_arg = getattr(self.args, "namespace", "default") or "default"
        skip_colors = getattr(self.args, "skip_colors", False)
        namespace_arg = namespace_arg.strip()
        all_namespaces = namespace_arg.lower() == "all"
        namespace_filter = None if all_namespaces else namespace_arg

        try:
            deployments = kubectl.list_deployments(
                namespace=namespace_filter,
                all_namespaces=all_namespaces,
            )
        except Exception as exc:  # noqa: BLE001
            if isinstance(exc, subprocess.CalledProcessError):
                kubectl.fail_from_kubectl(exc)
            fail_with_message(str(exc))

        rows = [_build_deployment_row(deployment) for deployment in deployments]
        if skip_colors:
            latest_versions = {}
        else:
            repositories = {row.repository for row in rows if row.repository}
            latest_versions = _get_latest_repo_versions(repositories)

        headers = [
            "#",
            "DEPLOYMENT",
            "NAMESPACE",
            "REVISION",
            "READY",
            "IMAGE_VERSION",
            "UPDATED",
        ]

        _print_legend(skip_colors)

        rows.sort(key=lambda row: row.name)

        formatted_rows = [
            [
                idx,
                row.name,
                row.namespace,
                row.revision,
                row.ready,
                _colorize_image_version(
                    row.image_version, row.repository, latest_versions, skip_colors
                ),
                row.updated,
            ]
            for idx, row in enumerate(rows, start=1)
        ]

        formatted_string = tabulate.tabulate(formatted_rows, headers, tablefmt="plain")
        print(formatted_string)


def _print_legend(skip_colors: bool) -> None:
    if skip_colors:
        return
    legend_rows = [
        colored("Green: Latest version", "green"),
        colored("Yellow: Not latest version", "yellow"),
        colored("Blue: Tag is SNAPSHOT", "blue"),
        colored("Grey: Lookup skipped or missing", "grey"),
    ]
    print("Legend:")
    for row in legend_rows:
        print(f"\t{row}")
    print()


@dataclass(frozen=True)
class DeploymentRow:
    name: str
    namespace: str
    revision: str
    ready: str
    updated: str
    image_version: str
    repository: str | None


def _build_deployment_row(deployment: dict[str, Any]) -> DeploymentRow:
    metadata: dict[str, Any] = deployment.get("metadata", {}) or {}
    spec: dict[str, Any] = deployment.get("spec", {}) or {}
    status: dict[str, Any] = deployment.get("status", {}) or {}
    annotations: dict[str, Any] = metadata.get("annotations", {}) or {}
    namespace = metadata.get("namespace", "default")
    name = metadata.get("name") or "unknown"

    ready = _format_ready(status, spec)
    updated = _format_deployment_timestamp(metadata, status.get("conditions", []) or [])
    revision = annotations.get("deployment.kubernetes.io/revision", "?")
    image_version, repository = _get_primary_image_details(spec)

    return DeploymentRow(
        name=name,
        namespace=namespace,
        revision=revision,
        ready=ready,
        updated=updated,
        image_version=image_version,
        repository=repository,
    )


def _get_primary_image_details(spec: dict[str, Any]) -> tuple[str, str | None]:
    containers: list[Any] = (
        spec.get("template", {}).get("spec", {}).get("containers", []) or []
    )
    if not containers:
        return "", None

    image = containers[0].get("image", "") or ""
    version = _extract_image_version(image)
    repository = _extract_ndla_repository_name(image)
    return version, repository


def _extract_ndla_repository_name(image: str) -> str | None:
    if not image:
        return None

    reference = image.split("@", 1)[0]
    last_slash = reference.rfind("/")
    last_colon = reference.rfind(":")
    repo_path = reference if last_colon <= last_slash else reference[:last_colon]

    ndla_index = repo_path.find("ndla/")
    if ndla_index == -1:
        return None

    return repo_path[ndla_index:]


def _colorize_image_version(
    version: str,
    repository: str | None,
    latest_versions: dict[str, str],
    skip_colors: bool,
) -> str:
    display_value = short_tag(version) or "-"
    if skip_colors:
        return display_value
    if version == "SNAPSHOT":
        return colored(display_value, "blue")
    if not repository:
        return colored(display_value, "grey")

    latest_version = latest_versions.get(repository)
    if latest_version is None:
        return colored(display_value, "grey")

    if version == latest_version:
        return colored(display_value, "green")

    return colored(display_value, "yellow")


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
        dt = datetime.datetime.fromisoformat(latest_ts)
        local_dt = dt.astimezone()
        return local_dt.strftime("%Y-%m-%d %H:%M:%S.%f %z %Z").strip()
    except ValueError:
        return latest_ts


def _get_latest_repo_versions(repositories: set[str]) -> dict[str, str]:
    if not repositories:
        return {}

    latest_versions: dict[str, str] = {}

    with ECR() as ecr:

        def _fetch_latest_tag(repository: str) -> str | None:
            try:
                images = ecr.get_images(repository)
            except Exception as exc:  # noqa: BLE001
                warning_message(f"Failed to fetch image info for {repository}: {exc}")
                return None

            images.sort(
                key=lambda image: (
                    image.get("imagePushedAt")
                    or datetime.datetime.min.replace(tzinfo=datetime.UTC)
                ),
                reverse=True,
            )

            for image in images:
                tags: list[str] = image.get("imageTags", []) or []
                primary_tag = _primary_tag(tags)
                if primary_tag:
                    return primary_tag

            return None

        max_workers = min(8, len(repositories))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_repo = {
                executor.submit(_fetch_latest_tag, repository): repository
                for repository in repositories
            }

            for future in as_completed(future_to_repo):
                repository = future_to_repo[future]
                try:
                    latest_tag = future.result()
                except Exception as exc:  # noqa: BLE001
                    warning_message(
                        f"Failed to resolve latest version for {repository}: {exc}"
                    )
                    continue

                if latest_tag:
                    latest_versions[repository] = latest_tag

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


def _primary_tag(tags: list[str]) -> str:
    if not tags:
        return ""

    master_tag = sanitize_docker_tag("main")

    for tag in tags:
        if COMMIT_TAG_PATTERN.fullmatch(tag):
            return tag

    for tag in tags:
        if tag not in {master_tag, settings.latest_tag, ""}:
            return tag

    return tags[0]
