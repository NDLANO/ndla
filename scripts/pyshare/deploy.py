#!/usr/bin/env python
# coding:utf-8
import argparse
import json
import subprocess
import time
from base64 import b64decode
from dataclasses import dataclass
from datetime import datetime
from time import struct_time
from typing import Any, Literal, Optional, TypedDict, cast

import docker
import requests

from . import ndla_settings as settings
from .command import Command
from .componentinfo import ComponentInfo
from .ecr import ECR
from .docker_tags import COMMIT_TAG_PATTERN, extract_branch_from_tags
from .helm import get_branch_of_component
from .kubectl import Kubectl
from .ndla_boto3 import AWSClient
from .ndla_utils import (
    cd,
    confirm,
    environment_is_correctly_set_up,
    env_folders,
    error_message,
    fail_with_message,
    get_all_local_components,
    get_component_in_current_dir,
    info_message,
    milestone_message,
    run_local,
    warning_message,
)

SLACK_ENDPOINT = "https://slack.com/api/chat.postMessage"


@dataclass(frozen=True)
class CompanionResource:
    """Describe an additional Kubernetes workload that should share the deployed image."""

    kind: Literal["deployment", "cronjob"]
    name: str
    container_name: str | None = None
    namespace: str | None = None


COMPANION_RESOURCES: dict[str, tuple[CompanionResource, ...]] = {
    "image-api": (CompanionResource(kind="deployment", name="image-api-raw"),),
    "search-api": (CompanionResource(kind="cronjob", name="search-api-index-job"),),
}


def _build_change_cause(component_info: ComponentInfo, image: str) -> str:
    """Return a change-cause annotation string shared between resources."""
    timestamp = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    return f"Deployed {image} to {component_info.environment} at {timestamp}"


def _resolve_container_image(
    containers: list[Any],
    component_name: str,
    resource_label: str,
    container_hint: str | None = None,
) -> tuple[str, str]:
    """Pick the most relevant container from a pod template and return its name and image."""
    if not containers:
        fail_with_message(f"No containers found in {resource_label} {component_name}.")

    def _is_valid_container(entry: Any) -> bool:
        return bool(isinstance(entry, dict) and entry.get("image"))

    preferred_name = container_hint or component_name
    container = next(
        (
            c
            for c in containers
            if _is_valid_container(c) and c.get("name") == preferred_name
        ),
        None,
    )

    if container is None:
        container = next((c for c in containers if _is_valid_container(c)), None)

    if not isinstance(container, dict):
        fail_with_message(
            f"Unexpected container definition for {resource_label} {component_name}."
        )
    typed_container = cast(dict[str, Any], container)

    container_name = typed_container.get("name", preferred_name)
    image = typed_container.get("image")
    if not image:
        fail_with_message(
            f"Could not determine current image for {resource_label} {component_name}."
        )
    return str(container_name), str(image)


def preload_k3d_image(component_info: ComponentInfo) -> None:
    """Preload the desired image into the k3d cluster to speed up deployment."""
    k3d_cluster_name = component_info.environment.removeprefix("k3d-")
    image_name = f"ndla/{component_info.component_name}:{component_info.tag}"
    info_message(
        f"Preloading image '{image_name}' into k3d cluster '{k3d_cluster_name}'"
    )

    subprocess.call(
        [
            "k3d",
            "image",
            "import",
            image_name,
            "--cluster",
            k3d_cluster_name,
        ]
    )


def _validate_branch(component_info: ComponentInfo) -> None:
    """Warn the user when deploying a non-master branch to remote environments."""
    if component_info.is_local_env():
        return

    branch = _release_branch_from_ecr(component_info)
    if not branch:
        branch = get_branch_of_component(
            component_info.component_name, component_info.tag
        )
    if branch != "master":
        warning_message(
            f"WARNING This release is not from master, but released from another branch ({branch})."
        )
        if not confirm("Are you sure you want to deploy?", default=False):
            fail_with_message("Canceled by user...")


def _release_branch_from_ecr(component_info: ComponentInfo) -> str | None:
    """Fetch the release branch encoded in the Docker image tags, if available."""
    release_tag = component_info.tag
    if not release_tag:
        return None

    with ECR() as ecr:
        image = ecr.get_image_by_tag(
            f"ndla/{component_info.component_name}", release_tag
        )

    if not image:
        return None

    tags = cast(list[str], image.get("imageTags", []))
    commit_tag = release_tag if COMMIT_TAG_PATTERN.fullmatch(release_tag) else None
    branch = extract_branch_from_tags(tags, commit_tag)
    if branch:
        return branch

    for tag in tags:
        if tag in (release_tag, settings.latest_tag):
            continue
        return tag

    return None


def _extract_container_image(
    deployment: dict[str, Any],
    component_info: ComponentInfo,
    container_hint: str | None = None,
) -> tuple[str, str]:
    """Return the container name and image currently used by the deployment."""
    containers = (
        deployment.get("spec", {})
        .get("template", {})
        .get("spec", {})
        .get("containers", [])
    )

    return _resolve_container_image(
        containers, component_info.component_name, "deployment", container_hint
    )


def _extract_cronjob_container_image(
    cronjob: dict[str, Any],
    component_info: ComponentInfo,
    container_hint: str | None = None,
) -> tuple[str, str]:
    """Return container details from a CronJob job template."""
    containers = (
        cronjob.get("spec", {})
        .get("jobTemplate", {})
        .get("spec", {})
        .get("template", {})
        .get("spec", {})
        .get("containers", [])
    )
    return _resolve_container_image(
        containers, component_info.component_name, "cronjob", container_hint
    )


def _build_target_image(current_image: str, tag: str) -> str:
    """Replace tag or digest in the current image reference with a new tag."""
    if "@" in current_image:
        base = current_image.split("@", 1)[0]
    elif ":" in current_image:
        base = current_image.rsplit(":", 1)[0]
    else:
        base = current_image
    return f"{base}:{tag}"


def _component_tag_key(component_name: str) -> str:
    """Derive the environment variable name that stores the component tag."""
    return f"{component_name.upper().replace('-', '_')}_TAG"


def _build_snapshot_component(component_info: ComponentInfo) -> dict[str, str]:
    """Build a snapshot artifact and return the environment variable mapping."""
    with cd(component_info.build_directory):
        subprocess.call(component_info.build_command())

    tag_key = _component_tag_key(component_info.component_name)
    return {tag_key: component_info.tag}


def _pull_docker_image(image_name: str, tag: str) -> None:
    """Pull a docker image from ECR and re-tag it for local use."""
    cli = docker.from_env(version="auto")
    image = f"ndla/{image_name}:{tag}"
    repo_url = (
        f"{settings.aws_accounts['prod']}.dkr.ecr.eu-central-1.amazonaws.com/{image}"
    )

    with ECR() as ecr:
        auth_token = ecr.get_login_token()

    username, password = (
        b64decode(auth_token["authorizationToken"]).decode("utf-8").split(":")
    )
    auth_config = {
        "username": username,
        "password": password,
        "registry": auth_token["proxyEndpoint"],
    }

    info_message(f"Pulling docker image '{repo_url}'")
    info_message("This might take some time...")
    pulled_image = cli.images.pull(repo_url, auth_config=auth_config)

    pulled_image.tag(image)

    if pulled_image:
        milestone_message(f"Docker image '{repo_url}' pulled successfully...")


def _fetch_and_load_component(component_info: ComponentInfo) -> dict[str, str]:
    """Fetch the correct docker image for a component and expose the tag."""
    if component_info.is_latest_tag():
        version = component_info.get_latest_release_key()
    else:
        version = component_info.tag

    _pull_docker_image(component_info.component_name, version)

    tag_key = _component_tag_key(component_info.component_name)
    return {tag_key: version}


def _fetch_and_load_all_components() -> dict[str, str]:
    """Load docker images for all default components."""
    component_tags = {}
    all_components = [
        component_name
        for component_name in get_all_local_components()
        if component_name not in settings.custom_components
    ]
    for component in all_components:
        tag_key, tag = list(
            _fetch_and_load_component(
                ComponentInfo(
                    settings.local_environment, component, settings.latest_tag
                )
            ).items()
        )[0]
        component_tags[tag_key] = tag
    return component_tags


def _deploy_to_local(component_info: ComponentInfo) -> None:
    """Deploy a component to the local docker-compose environment."""
    if component_info.is_full_deployment():
        env_vars = _fetch_and_load_all_components()
        run_local(f"docker compose -f {component_info.all_compose_file} stop", env_vars)
        if run_local(
            f"docker compose -f {component_info.all_compose_file} up -d", env_vars
        ):
            milestone_message("Successfully deployed all components")
        return

    if component_info.is_ndla_component():
        if component_info.is_snapshot_tag():
            env_vars = _build_snapshot_component(component_info)
        else:
            env_vars = _fetch_and_load_component(component_info)
    else:
        env_vars = {}

    run_local(
        f"docker compose -f {component_info.all_compose_file} "
        f"stop {component_info.component_name}",
        env_vars,
    )
    up_return_code = run_local(
        f"docker compose -f {component_info.all_compose_file} up -d --no-deps "
        f"{component_info.component_name}",
        env_vars,
    )

    if up_return_code == 0:
        milestone_message(f"Successfully deployed {component_info}")


AttachmentDict = TypedDict(
    "AttachmentDict",
    {
        "title": str,
        "title_link": str,
        "color": str,
        "ts": struct_time,
        "text": str,
    },
)


def send_ndla_slack_message(component_info: ComponentInfo) -> None:
    """Notify NDLA's Slack channel about a successful production deployment."""

    def create_attachment(
        clr: str, timestamp: struct_time, title: str, text: str, link: str
    ) -> AttachmentDict:
        return {
            "title": title,
            "title_link": link,
            "color": clr,
            "ts": timestamp,
            "text": text,
        }

    print("Sending slack message to NDLA")
    aws_username = (
        AWSClient.get_current_user().get("User", {}).get("UserName", "unknown")
    )
    tag = component_info.tag
    if tag == "latest":
        tag = component_info.get_latest_tag()
    repo = (
        "backend"
        if component_info.is_backend_component()
        else component_info.component_name
    )
    github_url = f"https://github.com/NDLANO/{repo}/tree/{tag}"
    description = (
        f"Ny versjon av {component_info.component_name} med commit {tag} er lagt ut "
        f"i {component_info.environment} av {aws_username}\n"
    )
    color = "#66e066"
    attachment = create_attachment(
        color, time.localtime(), component_info.component_name, description, github_url
    )

    payload_attachment = json.dumps([attachment])
    payload = {
        "token": settings.ndla_slack_token,
        "channel": "deploy",
        "username": settings.ndla_slack_username,
        "attachments": payload_attachment,
    }

    # Send message
    resp = requests.post(SLACK_ENDPOINT, data=payload)
    if resp.status_code != 200:
        raise Exception(
            f"Failed to publish results to slack: response ({resp.status_code}) "
            f"body was '{resp.text}'"
        )


def deploy(component_info: ComponentInfo, timeout: str = "5m0s") -> None:
    """Deploy a component using the default command wiring."""
    deploy_command = Deploy(argparse.Namespace())
    deploy_command.kubectl = Kubectl(component_info.environment)
    deploy_command.deploy_component(component_info, timeout=timeout)


def get_timeout(timeout: Optional[str], migration: bool | None = None) -> str:
    """Return a timeout value based on manual overrides and migration hints."""
    if timeout:
        return timeout
    if migration:
        return "30m0s"
    return "5m0s"


class Deploy(Command):
    kubectl: Kubectl | None = None

    def _require_kubectl(self) -> Kubectl:
        """Ensure kubectl has been initialised before it is used."""
        if self.kubectl is None:
            raise RuntimeError("Kubectl client is not initialized")
        return self.kubectl

    def deploy_component(
        self, component_info: ComponentInfo, timeout: str = "5m0s"
    ) -> None:
        """Deploy a specific component to its environment."""
        component_info.verify_for_deployment()
        milestone_message(
            f"Deploying {component_info.component_name}:{component_info.tag} "
            f"to {component_info.environment}"
        )

        if component_info.is_docker_env():
            _deploy_to_local(component_info)
        else:
            self._deploy_to_server(component_info, timeout)

    def _deploy_to_server(
        self,
        component_info: ComponentInfo,
        timeout: str,
    ) -> None:
        """Handle deployment to remote (non-local) Kubernetes clusters."""
        if not environment_is_correctly_set_up():
            error_message("Environment is not correctly set up. Cant deploy")
            return

        blacklisted_components = settings.blacklisted_deployments.get(
            component_info.environment, []
        )
        if component_info.component_name in blacklisted_components:
            error_message(
                f"The following components are blacklisted in environment "
                f"'{component_info.environment}': "
                f"[{', '.join(blacklisted_components)}]"
            )
            return

        _validate_branch(component_info)

        if component_info.is_k3d_env():
            if component_info.is_ndla_component():
                if component_info.is_snapshot_tag():
                    _build_snapshot_component(component_info)
                else:
                    _fetch_and_load_component(component_info)
            preload_k3d_image(component_info)

        new_image = self._update_deployment_image(component_info, timeout)
        milestone_message(
            f"Deployment '{component_info.component_name}' is running image '{new_image}'."
        )
        self._deploy_companions(component_info, timeout)

        if component_info.is_production_env():
            send_ndla_slack_message(component_info)

    def _deploy_companions(self, component_info: ComponentInfo, timeout: str) -> None:
        """Update any companion workloads that should inherit this deployment's image."""
        companions = COMPANION_RESOURCES.get(component_info.component_name, ())
        if not companions:
            return

        tag = component_info.tag
        for companion in companions:
            companion_info = ComponentInfo(
                component_info.environment,
                companion.name,
                tag,
            )
            namespace = companion.namespace or companion_info.namespace
            info_message(
                f"Updating companion {companion.kind} '{companion.name}' "
                f"in namespace '{namespace}' to match '{component_info.component_name}'."
            )

            match companion.kind:
                case "deployment":
                    self._update_deployment_image(
                        companion_info,
                        timeout,
                        namespace_override=namespace,
                        container_hint=companion.container_name,
                    )
                case "cronjob":
                    self._update_cronjob_image(
                        companion_info,
                        namespace,
                        container_hint=companion.container_name,
                    )

    def _update_deployment_image(
        self,
        component_info: ComponentInfo,
        timeout: str,
        *,
        namespace_override: str | None = None,
        container_hint: str | None = None,
    ) -> str:
        """Patch the deployment to point to a new image and wait for rollout."""
        namespace = namespace_override or component_info.namespace
        deployment = self._get_deployment(component_info, namespace)
        container_name, current_image = _extract_container_image(
            deployment, component_info, container_hint
        )
        desired_image = _build_target_image(current_image, component_info.tag)

        if current_image == desired_image:
            info_message(
                f"Deployment '{component_info.component_name}' already uses image '{desired_image}'."
            )
            return current_image
        info_message(
            f"Updating deployment '{component_info.component_name}' in namespace "
            f"'{namespace}' from '{current_image}' to '{desired_image}'."
        )
        kubectl = self._require_kubectl()

        try:
            kubectl.set_deployment_image(
                component_info.component_name,
                container_name,
                desired_image,
                namespace=namespace,
            )
        except subprocess.CalledProcessError as exc:
            kubectl.fail_from_kubectl(exc)

        self._annotate_change_cause(component_info, namespace, desired_image)
        self._wait_for_rollout(component_info, namespace, timeout)

        return desired_image

    def _update_cronjob_image(
        self,
        component_info: ComponentInfo,
        namespace: str,
        *,
        container_hint: str | None = None,
    ) -> str:
        """Patch a CronJob to ensure it runs the same image tag."""
        cronjob = self._get_cronjob(component_info, namespace)
        container_name, current_image = _extract_cronjob_container_image(
            cronjob, component_info, container_hint
        )
        desired_image = _build_target_image(current_image, component_info.tag)

        if current_image == desired_image:
            info_message(
                f"CronJob '{component_info.component_name}' already uses image '{desired_image}'."
            )
            return current_image

        info_message(
            f"Updating CronJob '{component_info.component_name}' in namespace "
            f"'{namespace}' from '{current_image}' to '{desired_image}'."
        )
        kubectl = self._require_kubectl()
        try:
            kubectl.set_cronjob_image(
                component_info.component_name,
                container_name,
                desired_image,
                namespace=namespace,
            )
        except subprocess.CalledProcessError as exc:
            kubectl.fail_from_kubectl(exc)

        self._annotate_cronjob_change_cause(component_info, namespace, desired_image)
        return desired_image

    def _get_deployment(
        self, component_info: ComponentInfo, namespace: str
    ) -> dict[str, Any]:
        """Retrieve the deployment definition for the given component."""
        kubectl = self._require_kubectl()
        try:
            deployment = kubectl.get_deployment(
                component_info.component_name, namespace=namespace
            )
            return deployment
        except subprocess.CalledProcessError as exc:
            kubectl.fail_from_kubectl(exc)
        except RuntimeError as exc:
            fail_with_message(str(exc))
        except json.JSONDecodeError as exc:
            fail_with_message(
                f"Failed to parse deployment information for "
                f"{component_info.component_name}: {exc}"
            )
        raise RuntimeError("Unreachable code reached in _get_deployment")

    def _get_cronjob(
        self, component_info: ComponentInfo, namespace: str
    ) -> dict[str, Any]:
        """Retrieve the CronJob definition for the given component."""
        kubectl = self._require_kubectl()
        try:
            cronjob = kubectl.get_cronjob(
                component_info.component_name, namespace=namespace
            )
            return cronjob
        except subprocess.CalledProcessError as exc:
            kubectl.fail_from_kubectl(exc)
        except RuntimeError as exc:
            fail_with_message(str(exc))
        except json.JSONDecodeError as exc:
            fail_with_message(
                f"Failed to parse cronjob information for "
                f"{component_info.component_name}: {exc}"
            )
        raise RuntimeError("Unreachable code reached in _get_cronjob")

    def _annotate_change_cause(
        self, component_info: ComponentInfo, namespace: str, image: str
    ) -> None:
        """Add a change-cause annotation with deployment metadata."""
        change_cause = _build_change_cause(component_info, image)
        kubectl = self._require_kubectl()
        try:
            kubectl.annotate_deployment(
                component_info.component_name,
                {"kubernetes.io/change-cause": change_cause},
                namespace=namespace,
                overwrite=True,
            )
        except subprocess.CalledProcessError as exc:
            kubectl.fail_from_kubectl(exc)

    def _annotate_cronjob_change_cause(
        self, component_info: ComponentInfo, namespace: str, image: str
    ) -> None:
        """Add a change-cause annotation for CronJobs."""
        change_cause = _build_change_cause(component_info, image)
        kubectl = self._require_kubectl()
        try:
            kubectl.annotate_cronjob(
                component_info.component_name,
                {"kubernetes.io/change-cause": change_cause},
                namespace=namespace,
                overwrite=True,
            )
        except subprocess.CalledProcessError as exc:
            kubectl.fail_from_kubectl(exc)

    def _wait_for_rollout(
        self, component_info: ComponentInfo, namespace: str, timeout: str
    ) -> None:
        """Wait for the Kubernetes rollout to finish."""
        info_message(
            f"Waiting for rollout of deployment '{component_info.component_name}' (timeout {timeout})."
        )
        kubectl = self._require_kubectl()
        try:
            kubectl.wait_for_deployment_rollout(
                component_info.component_name,
                timeout,
                namespace=namespace,
            )
        except subprocess.CalledProcessError as exc:
            kubectl.fail_from_kubectl(exc)

    def start(self) -> None:
        """Entry point when the command is invoked from the CLI."""
        self.args.component = (
            get_component_in_current_dir()
            if self.args.component is None
            else self.args.component
        )

        timeout = get_timeout(self.args.timeout)
        component = ComponentInfo(
            self.args.environment, self.args.component, self.args.tag
        )
        self.kubectl = Kubectl(component.environment)
        self.deploy_component(component, timeout=timeout)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        """Register CLI arguments for the deploy command."""
        parser.description = "Deploy a component to specified environment"
        parser.epilog = (
            "Example:\n"
            f"        $ {parser.prog} <environment> <component> <tag> # Deploys component with specified tag to specified environment.\n"
            f"        $ {parser.prog} <environment> <component> # Deploys the latest revision from master of the component to specified environment.\n"
            f"        $ {parser.prog} <environment> # Deploys the latest revision from master of the component in current directory to specified environment.\n"
        )
        parser.formatter_class = argparse.RawDescriptionHelpFormatter

        env_arg = parser.add_argument("environment", help="Environment")
        env_arg.completer = lambda **kwargs: env_folders(include_local=True)  # type: ignore[attr-defined]
        component_arg = parser.add_argument(
            "component", nargs="?", help="Component to deploy. Pass 'all' to deploy all"
        )
        component_arg.completer = lambda **kwargs: get_all_local_components() + ["all"]  # type: ignore[attr-defined]
        tag_arg = parser.add_argument(
            "tag",
            nargs="?",
            help="Revision of component to deploy, pass latest to deploy last master release.",
        )
        tag_arg.completer = lambda **kwargs: ["latest"]  # type: ignore[attr-defined]
        parser.add_argument(
            "--timeout",
            "-t",
            help="Timeout before rollback if atomic upgrade not finished, defaults to: 5m0s",
        )

    @staticmethod
    def help() -> str:
        return "Deploy a component to the given environment"
