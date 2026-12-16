import subprocess
from argparse import ArgumentParser, Namespace
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import tabulate
from termcolor import colored

from .. import ndla_settings as settings
from ..command import Command
from ..componentinfo import ComponentInfo
from ..deploy import deploy, get_timeout
from ..deploy_helpers.deploy_notices import (
    confirm_deploy_notices,
    report_deploy_notices,
)
from ..deploy_helpers.images import image_tag
from ..docker_tags import COMMIT_TAG_PATTERN, short_tag
from ..ecr import ECR
from ..kubectl import Kubectl
from ..ndla_utils import (
    fail_with_message,
    info_message,
    milestone_message,
)


@dataclass(frozen=True)
class DeploymentRevision:
    image: str
    tag: str


def _deployment_image_for_component(
    deployment: dict[str, Any], component_name: str
) -> str | None:
    containers = (
        deployment.get("spec", {})
        .get("template", {})
        .get("spec", {})
        .get("containers", [])
    )
    if not containers:
        return None

    container = next(
        (
            c
            for c in containers
            if isinstance(c, dict) and c.get("name") == component_name
        ),
        None,
    )
    if container is None:
        container = containers[0]
    if not isinstance(container, dict):
        return None

    image = container.get("image")
    return str(image) if image else None


def _image_digest(image: str) -> str | None:
    if "@" not in image:
        return None
    return image.split("@", 1)[1]


def _repository_from_image(image: str) -> str | None:
    without_digest = image.split("@", 1)[0]
    without_tag = (
        without_digest.rsplit(":", 1)[0] if ":" in without_digest else without_digest
    )
    parts = without_tag.split("/", 1)
    if len(parts) == 2:
        return parts[1]
    return without_tag or None


def _short_repository(image: str) -> str:
    repository = _repository_from_image(image)
    if not repository:
        return image
    return repository


def _format_existing(info: DeploymentRevision | None) -> str:
    if info is None:
        return colored("MISSING (Component not deployed)", "yellow")
    return colored(
        f"{short_tag(info.tag) or 'n/a'} ({_short_repository(info.image)})",
        attrs=["dark"],
    )


def _format_new(
    existing: DeploymentRevision | None, new: DeploymentRevision | None
) -> str:
    if new is None:
        return colored("MISSING (Skipping deployment)", "red")
    if existing and existing.tag == new.tag:
        return "ALREADY DEPLOYED (Skipping deployment)"
    return f"{short_tag(new.tag) or 'n/a'} ({_short_repository(new.image)})"


class MigrateDeployments(Command):
    @staticmethod
    def help() -> str:
        return "Migrate deployed versions from one environment to another."

    def __init__(self, args: Namespace):
        super().__init__(args)

        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment
        self._ecr_clients: dict[str, ECR] = {}
        self._ecr_cache: dict[tuple[str, str], list[dict[str, Any]]] = {}
        self._digest_tag_cache: dict[tuple[str, str, str], str] = {}

    def generate_version_table(
        self,
        components: Iterable[str],
        from_deployments: dict[str, DeploymentRevision],
        to_deployments: dict[str, DeploymentRevision],
    ) -> str:
        headers = [
            colored(x, attrs=["bold"])
            for x in ["Component", "Existing Version", "", "New Version"]
        ]
        rows = []

        for name in components:
            existing = to_deployments.get(name)
            upcoming = from_deployments.get(name)
            existing_display = _format_existing(existing)
            new_display = _format_new(existing, upcoming)

            row = [name, existing_display, "->", new_display]
            if upcoming is None:
                row = [colored(x, "red") for x in row]
            elif existing and existing.tag == upcoming.tag:
                row = [colored(x, "green") for x in row]
            rows.append(row)

        tabs = tabulate.tabulate(rows, headers, tablefmt="plain")
        return tabs

    def start(self) -> None:
        raw_components: list[str] = self.args.component or []
        if not raw_components:
            fail_with_message(
                "No components specified. Use -c/--component to list components to migrate."
            )

        # Preserve order while removing duplicates
        components_to_migrate = list(dict.fromkeys(raw_components))

        if not self.from_env or self.from_env == "latest":
            from_deployments = self._collect_latest_versions(components_to_migrate)
        else:
            from_deployments = self._collect_environment_versions(
                self.from_env, components_to_migrate
            )

        to_deployments = self._collect_environment_versions(
            self.to_env, components_to_migrate
        )

        info_message(f"Deploying the following versions to {self.to_env}", bold=True)
        tabs = self.generate_version_table(
            components_to_migrate, from_deployments, to_deployments
        )
        print("\n" + tabs + "\n")

        notices_found = report_deploy_notices(
            self._changed_version_ranges(
                components_to_migrate, from_deployments, to_deployments
            )
        )
        if notices_found:
            print()

        proceed = self.args.yes or confirm_deploy_notices(
            "Breaking changes or deploy notices are listed above. Are you sure you would like to continue?"
            if notices_found
            else "Are you sure you would like to continue?"
        )
        if proceed:
            milestone_message(f"Deploying the following versions to {self.to_env}...")

            for name in components_to_migrate:
                new_revision = from_deployments.get(name)
                if new_revision is None:
                    milestone_message(
                        f"Skipping deploy of {name}: no source version available."
                    )
                    continue
                if not new_revision.tag:
                    milestone_message(
                        f"Skipping deploy of {name}: unable to determine tag for image '{new_revision.image}'."
                    )
                    continue

                info = ComponentInfo(self.to_env, name, new_revision.tag)
                current_revision = to_deployments.get(name)
                if current_revision and current_revision.tag == new_revision.tag:
                    msg = f"Skipping deploy of {info} since {info} is already deployed in '{self.to_env}' environment"
                    milestone_message(msg)
                    continue

                timeout = get_timeout(self.args.timeout, self.args.migration)
                deploy(info, timeout=timeout, assume_yes=self.args.yes)

            milestone_message("Deployments finished!")

    @staticmethod
    def _changed_version_ranges(
        components: Iterable[str],
        from_deployments: dict[str, DeploymentRevision],
        to_deployments: dict[str, DeploymentRevision],
    ) -> list[tuple[str, str, str]]:
        ranges: list[tuple[str, str, str]] = []
        for name in components:
            existing = to_deployments.get(name)
            upcoming = from_deployments.get(name)
            if existing and upcoming and existing.tag != upcoming.tag:
                ranges.append((name, existing.tag, upcoming.tag))
        return ranges

    def _collect_environment_versions(
        self, environment: str, components: Iterable[str]
    ) -> dict[str, DeploymentRevision]:
        kubectl_context = "k3d-ndlalocal" if environment == "local" else environment
        kubectl = Kubectl(kubectl_context)
        revisions: dict[str, DeploymentRevision] = {}
        ecr_env = environment if environment in settings.aws_accounts else "prod"

        for component in components:
            component_info = ComponentInfo(environment, component, None)
            namespace = component_info.namespace
            try:
                deployment = kubectl.get_deployment(component, namespace=namespace)
            except subprocess.CalledProcessError:
                info_message(
                    f"Component '{component}' not found in environment '{environment}'.",
                    bold=False,
                )
                continue
            except RuntimeError as exc:
                info_message(
                    f"Unable to fetch deployment '{component}' in '{environment}': {exc}",
                    bold=False,
                )
                continue

            image = _deployment_image_for_component(deployment, component)
            if not image:
                info_message(
                    f"Deployment '{component}' in '{environment}' has no container image.",
                    bold=False,
                )
                continue

            tag = image_tag(image)
            if not tag:
                digest = _image_digest(image)
                repository = _repository_from_image(image)
                if digest and repository:
                    tag = self._lookup_tag_for_digest(repository, digest, ecr_env) or ""

            if not tag:
                info_message(
                    f"Unable to determine tag for '{component}' in environment '{environment}'.",
                    bold=False,
                )
                continue

            revisions[component] = DeploymentRevision(image=image, tag=tag)

        return revisions

    def _collect_latest_versions(
        self, components: Iterable[str]
    ) -> dict[str, DeploymentRevision]:
        revisions: dict[str, DeploymentRevision] = {}
        ecr_env = "prod"

        for component in components:
            repo = f"ndla/{component}"
            details = self._get_ecr_images(repo, ecr_env)
            latest = self._latest_tagged_image(details)
            if not latest:
                info_message(
                    f"No tagged images found in ECR for repository '{repo}'.",
                    bold=False,
                )
                continue
            tags = latest.get("imageTags", [])
            if not tags:
                continue
            tag = next((t for t in tags if COMMIT_TAG_PATTERN.fullmatch(t)), tags[0])
            revisions[component] = DeploymentRevision(
                image=f"{repo}:{tag}",
                tag=tag,
            )
        return revisions

    def _latest_tagged_image(
        self, details: list[dict[str, Any]]
    ) -> dict[str, Any] | None:
        if not details:
            return None
        sorted_details = sorted(
            details,
            key=lambda item: item.get("imagePushedAt") or datetime.min,
            reverse=True,
        )
        for entry in sorted_details:
            if entry.get("imageTags"):
                return entry
        return None

    def _lookup_tag_for_digest(
        self, repository: str, digest: str, env: str
    ) -> str | None:
        cache_key = (env, repository, digest)
        if cache_key in self._digest_tag_cache:
            return self._digest_tag_cache[cache_key]

        for entry in self._get_ecr_images(repository, env):
            if entry.get("imageDigest") == digest:
                raw_tags = entry.get("imageTags")
                if not isinstance(raw_tags, list):
                    continue
                tag = next((t for t in raw_tags if isinstance(t, str)), None)
                if tag is not None:
                    self._digest_tag_cache[cache_key] = tag
                    return tag
        return None

    def _get_ecr_images(self, repository: str, env: str) -> list[dict[str, Any]]:
        cache_key = (env, repository)
        if cache_key in self._ecr_cache:
            return self._ecr_cache[cache_key]

        client_env = env if env in settings.aws_accounts else "prod"
        with self._get_ecr_client(client_env) as client:
            try:
                images = client.get_images(repository)
            except Exception as exc:  # noqa: BLE001
                info_message(
                    f"Failed to fetch images for repository '{repository}' in '{client_env}': {exc}",
                    bold=False,
                )
                images = []

            self._ecr_cache[cache_key] = images
            return images

    def _get_ecr_client(self, env: str) -> ECR:
        if env not in self._ecr_clients:
            self._ecr_clients[env] = ECR(env)
        return self._ecr_clients[env]

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = MigrateDeployments.help()
        parser.add_argument(
            "from_environment",
            nargs="?",
            help="Environment to get versions of components to deploy. Skip this or use 'latest' to deploy latest version to to_environment.",
        )
        parser.add_argument(
            "to_environment", help="Environment to deploy components in."
        )

        parser.add_argument(
            "-c",
            "--component",
            help="Name of component to migrate database for. Can be specified multiple times.",
            action="append",
        )
        parser.add_argument(
            "-m",
            "--missing",
            action="store_true",
            help="Dont skip deployments that are missing in the receiving environment.",
        )
        parser.add_argument(
            "--yes",
            "-y",
            action="store_true",
            help="Skip interactive checks to make sure you know what you are doing.",
        )

        parser.add_argument(
            "--timeout",
            "-t",
            help="Timeout before rollback if atomic upgrade not finished, defaults to: 5m0s",
        )
        parser.add_argument(
            "--extra-env",
            "-e",
            help="Extra environment variable to add to deployment",
            action="append",
        )
        parser.add_argument(
            "--migration",
            "-l",
            help="Pass migration environment variable to chart, this will disable liveness health checks and allow deployment to take a long time.",
            action="store_true",
        )
