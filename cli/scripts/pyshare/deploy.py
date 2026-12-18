import argparse
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, cast

from pyshare.deploy_helpers.deploy_hooks import run_post_deploy_hooks
from pyshare.deploy_helpers.local import get_remote_image_name

from . import ndla_settings as settings
from .command import Command
from .componentinfo import ComponentInfo
from .deploy_helpers.commit_tags import expand_commit_tag
from .deploy_helpers.companions import get_companions
from .deploy_helpers.deploy_notices import (
    DeployNoticeLookupError,
    confirm_deploy_notices,
    report_deploy_notices,
)
from .deploy_helpers.fast_forward import (
    BRANCH_BUILD_PROTECTION,
    fast_forward_blocker,
)
from .deploy_helpers.images import (
    build_change_cause,
    build_target_image_for_component,
    extract_cronjob_container_image,
    extract_deployment_container_image,
    image_tag,
)
from .deploy_helpers.local import (
    build_snapshot_component,
    deploy_to_local_environment,
    fetch_and_load_component,
    preload_k3d_image,
)
from .deploy_helpers.notifications import DeploymentInfo
from .docker_tags import COMMIT_TAG_PATTERN, extract_branch_from_tags
from .ecr import ECR
from .kubectl import Kubectl
from .ndla_utils import (
    confirm,
    env_folders,
    environment_is_correctly_set_up,
    error_message,
    fail_with_message,
    get_all_local_components,
    get_component_in_current_dir,
    info_message,
    milestone_message,
    warning_message,
)


def _validate_branch(component_info: ComponentInfo, assume_yes: bool = False) -> None:
    """Warn the user when deploying a non-master branch to remote environments."""
    if component_info.is_local_env():
        return

    branch = _release_branch_from_ecr(component_info)
    if branch not in ["main", "master"]:
        warning_message(
            f"WARNING This release is not from default branch, but released from another branch ({branch})."
        )
        if not assume_yes and not confirm(
            "Are you sure you want to deploy?", default=False
        ):
            fail_with_message("Canceled by user...")


def _release_branch_from_ecr(component_info: ComponentInfo) -> str | None:
    """Fetch the release branch encoded in the Docker image tags, if available."""
    release_tag = component_info.tag
    if not release_tag:
        return None

    with ECR() as ecr:
        image = ecr.get_image_by_tag(
            f"ndla/{component_info.component_name}", [release_tag]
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


def _report_skipped_deploy(component_info: ComponentInfo, reason: str) -> None:
    """Tell why a deploy was skipped, also in the job summary when running in GitHub Actions."""
    component = component_info.component_name
    environment = component_info.environment
    warning_message(f"Skipping deploy of {component} to {environment}: {reason}.")

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return
    with open(summary_path, "a", encoding="utf-8") as summary:
        summary.write(
            f"## ⏭️ Skipped deploy of `{component}` to `{environment}`\n\n"
            f"{reason}.\n\n"
            f"Run `ndla deploy {environment} {component} latest` to deploy the latest release from main.\n"
        )


def deploy(
    component_info: ComponentInfo, timeout: str = "5m0s", assume_yes: bool = False
) -> None:
    """Deploy a component using the default command wiring."""
    deploy_command = Deploy(argparse.Namespace())
    deploy_command.kubectl = Kubectl(component_info.environment)
    deploy_command.assume_yes = assume_yes
    deploy_command.deploy_component(component_info, timeout=timeout)


def get_timeout(timeout: str | None, migration: bool | None = None) -> str:
    """Return a timeout value based on manual overrides and migration hints."""
    if timeout:
        return timeout
    if migration:
        return "30m0s"
    return "5m0s"


class Deploy(Command):
    kubectl: Kubectl | None = None
    assume_yes: bool = False
    check_deploy_notices: bool = False
    fast_forward: bool = False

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

        if component_info.is_full_deployment() and component_info.is_k3d_env():
            self._deploy_all_to_k3d(component_info, timeout)
            return

        milestone_message(
            f"Deploying {component_info.component_name}:{component_info.tag} "
            f"to {component_info.environment}"
        )

        if component_info.is_docker_env():
            deploy_to_local_environment(component_info)
        else:
            self._deploy_to_server(component_info, timeout)

    def _k3d_deployable_components(self) -> list[str]:
        """Return NDLA components that exist as deployments in the k3d cluster."""
        kubectl = self._require_kubectl()
        try:
            deployments = kubectl.list_deployments(all_namespaces=True)
        except subprocess.CalledProcessError as exc:
            kubectl.fail_from_kubectl(exc)

        deployment_names = {
            deployment.get("metadata", {}).get("name") for deployment in deployments
        }
        return [
            component
            for component in get_all_local_components()
            if component not in settings.custom_components
            and component in deployment_names
        ]

    def _deploy_all_to_k3d(self, component_info: ComponentInfo, timeout: str) -> None:
        """Build and deploy every NDLA component to the k3d cluster in parallel."""
        if not environment_is_correctly_set_up():
            fail_with_message("Environment is not correctly set up. Cant deploy")

        components = self._k3d_deployable_components()
        if not components:
            warning_message(
                f"No deployable NDLA components found in '{component_info.environment}'."
            )
            return

        requested_tag = component_info.requested_tag
        workers = min(getattr(self.args, "jobs", None) or 4, len(components))
        milestone_message(
            f"Deploying {len(components)} components to "
            f"{component_info.environment} ({workers} in parallel)."
        )

        def deploy_one(component_name: str) -> None:
            info = ComponentInfo(
                component_info.environment,
                component_name,
                expand_commit_tag(component_name, requested_tag),
            )
            self._deploy_to_server(info, timeout)

        failures: dict[str, str] = {}
        succeeded: list[str] = []
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = {executor.submit(deploy_one, name): name for name in components}
            for future in as_completed(futures):
                name = futures[future]
                try:
                    # fail_with_message raises SystemExit, so catch BaseException.
                    future.result()
                    succeeded.append(name)
                    milestone_message(f"[{name}] deploy finished.")
                except BaseException as exc:  # noqa: BLE001
                    failures[name] = str(exc) or exc.__class__.__name__
                    error_message(f"[{name}] deploy failed: {failures[name]}")

        milestone_message(
            f"Deployed {len(succeeded)}/{len(components)} components to "
            f"{component_info.environment}."
        )
        if failures:
            failed_list = ", ".join(sorted(failures))
            fail_with_message(f"Failed to deploy: {failed_list}")

    def _deploy_to_server(
        self,
        component_info: ComponentInfo,
        timeout: str,
    ) -> None:
        """Handle deployment to remote (non-local) Kubernetes clusters."""
        if not environment_is_correctly_set_up():
            fail_with_message("Environment is not correctly set up. Cant deploy")

        if self.fast_forward:
            blocker = self._fast_forward_blocker(component_info)
            if blocker:
                _report_skipped_deploy(component_info, blocker)
                return

        _validate_branch(component_info, self.assume_yes)

        if component_info.is_k3d_env():
            full_image_tag = None
            if component_info.is_ndla_component():
                if component_info.is_snapshot_tag():
                    build_snapshot_component(component_info)
                    full_image_tag = (
                        f"ndla/{component_info.component_name}:{component_info.tag}"
                    )
                else:
                    fetch_and_load_component(component_info)
                    full_image_tag = get_remote_image_name(
                        component_info.component_name, component_info.tag
                    )
            preload_k3d_image(full_image_tag, component_info)

        deploy_info = self._update_deployment_image(
            component_info, timeout, check_notices=self.check_deploy_notices
        )
        milestone_message(
            f"Deployment '{component_info.component_name}' is running image '{deploy_info.new_image}'."
        )
        self._deploy_companions(component_info, timeout)

        run_post_deploy_hooks(component_info, deploy_info)

    def _fast_forward_blocker(self, component_info: ComponentInfo) -> str | None:
        """Return why the running image shouldn't be replaced, or None if it can be."""
        deployment = self._get_deployment(component_info, component_info.namespace)
        _, current_image = extract_deployment_container_image(
            deployment, component_info
        )
        annotations: dict[str, str] = (
            deployment.get("metadata", {}).get("annotations") or {}
        )
        try:
            return fast_forward_blocker(
                current_image,
                component_info.tag,
                annotations.get("kubernetes.io/change-cause"),
            )
        except DeployNoticeLookupError as exc:
            fail_with_message(
                f"Could not check if this is a fast-forward of {current_image}: {exc}"
            )

    def _deploy_companions(self, component_info: ComponentInfo, timeout: str) -> None:
        """Update any companion workloads that should inherit this deployment's image."""
        companions = get_companions(component_info.component_name)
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
        check_notices: bool = False,
    ) -> DeploymentInfo:
        """Patch the deployment to point to a new image and wait for rollout."""
        namespace = namespace_override or component_info.namespace
        deployment = self._get_deployment(component_info, namespace)
        container_name, current_image = extract_deployment_container_image(
            deployment, component_info, container_hint
        )
        desired_image = build_target_image_for_component(current_image, component_info)
        deploy_info = DeploymentInfo(
            component_info.component_name, current_image, desired_image
        )

        if current_image == desired_image:
            if component_info.is_k3d_env():
                info_message(
                    f"Deployment '{component_info.component_name}' already uses image "
                    f"'{desired_image}'; restarting to pick up the rebuilt image."
                )
                self._restart_deployment(
                    component_info, namespace, timeout, desired_image
                )
                return deploy_info
            info_message(
                f"Deployment '{component_info.component_name}' already uses image '{desired_image}'."
            )
            return deploy_info

        if check_notices and not component_info.is_local_env():
            self._confirm_deploy_notices(component_info, current_image, desired_image)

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

        return deploy_info

    def _confirm_deploy_notices(
        self, component_info: ComponentInfo, current_image: str, desired_image: str
    ) -> None:
        """Show breaking changes and deploy notices between the images and ask to continue."""
        found = report_deploy_notices(
            [
                (
                    component_info.component_name,
                    image_tag(current_image),
                    image_tag(desired_image),
                )
            ]
        )
        if (
            found
            and not self.assume_yes
            and not confirm_deploy_notices("Deploy anyway?")
        ):
            fail_with_message("Canceled by user...")

    def _restart_deployment(
        self,
        component_info: ComponentInfo,
        namespace: str,
        timeout: str,
        image: str,
    ) -> None:
        """Restart a deployment so it picks up a rebuilt image reusing the same tag."""
        kubectl = self._require_kubectl()
        try:
            kubectl.restart_deployment(
                component_info.component_name,
                namespace=namespace,
            )
        except subprocess.CalledProcessError as exc:
            kubectl.fail_from_kubectl(exc)

        self._annotate_change_cause(component_info, namespace, image)
        self._wait_for_rollout(component_info, namespace, timeout)

    def _update_cronjob_image(
        self,
        component_info: ComponentInfo,
        namespace: str,
        *,
        container_hint: str | None = None,
    ) -> str:
        """Patch a CronJob to ensure it runs the same image tag."""
        cronjob = self._get_cronjob(component_info, namespace)
        container_name, current_image = extract_cronjob_container_image(
            cronjob, component_info, container_hint
        )
        desired_image = build_target_image_for_component(current_image, component_info)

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
        change_cause = build_change_cause(component_info, image)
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
        change_cause = build_change_cause(component_info, image)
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
        self.assume_yes = self.args.yes
        self.check_deploy_notices = True
        self.fast_forward = self.args.fast_forward
        component = ComponentInfo(
            self.args.environment,
            self.args.component,
            expand_commit_tag(self.args.component, self.args.tag),
        )
        if self.fast_forward and component.is_local_env():
            fail_with_message("--fast-forward is only supported in remote environments")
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
            f"        $ {parser.prog} k3d all # Builds and deploys all NDLA components to the k3d cluster in parallel.\n"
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
            help="Commit to deploy, which can be abbreviated. Pass latest to deploy last master release.",
        )
        tag_arg.completer = lambda **kwargs: ["latest"]  # type: ignore[attr-defined]
        parser.add_argument(
            "--timeout",
            "-t",
            help="Timeout before rollback if atomic upgrade not finished, defaults to: 5m0s",
        )
        parser.add_argument(
            "--jobs",
            "-j",
            type=int,
            default=4,
            help="Number of components to build/deploy in parallel when deploying 'all' to k3d, defaults to: 4",
        )
        parser.add_argument(
            "--yes",
            "-y",
            action="store_true",
            help="Skip interactive confirmations (non-default-branch releases, breaking changes and deploy notices).",
        )
        parser.add_argument(
            "--fast-forward",
            action="store_true",
            help=(
                "Only deploy if the running version is an ancestor of the one being deployed. "
                f"Builds from other branches are replaced after {BRANCH_BUILD_PROTECTION.days} days."
            ),
        )

    @staticmethod
    def help() -> str:
        return "Deploy a component to the given environment"
