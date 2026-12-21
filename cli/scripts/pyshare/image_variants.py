import argparse
import subprocess
import time
from copy import deepcopy
from typing import Any

from .command import Command
from .componentinfo import ComponentInfo
from .deploy_helpers.commit_tags import expand_commit_tag
from .deploy_helpers.images import (
    build_target_image_for_component,
    extract_deployment_container_image,
)
from .kubectl import Jobs, Kubectl
from .ndla_utils import (
    env_folders,
    fail_with_message,
    info_message,
    milestone_message,
    random_string,
    warning_message,
)

COMPONENT_NAME = "image-api"
ENABLED_ENV_KEY = "STANDALONE_VARIANT_GENERATION_ENABLED"
MODE_ENV_KEY = "STANDALONE_VARIANT_GENERATION_MODE"
AVAILABLE_MODES = ["MissingOnly", "ReplaceAll"]


def _normalize_mode(value: str) -> str:
    """Accept any casing on the command line, but pass the exact enum name to image-api."""
    for mode in AVAILABLE_MODES:
        if mode.lower() == value.lower():
            return mode
    return value


def _set_env_value(container: dict[str, Any], name: str, value: str) -> None:
    env_list = container.setdefault("env", [])
    for env in env_list:
        if env.get("name") == name:
            env["value"] = value
            env.pop("valueFrom", None)
            return
    env_list.append({"name": name, "value": value})


def _build_job_manifest(
    kubectl: Kubectl,
    component_info: ComponentInfo,
    job_name: str,
    mode: str,
) -> dict[str, Any]:
    """Derive a one-shot Job from the image-api deployment running in the environment."""
    try:
        deployment = kubectl.get_deployment(
            component_info.component_name, namespace=component_info.namespace
        )
    except subprocess.CalledProcessError as exc:
        kubectl.fail_from_kubectl(exc)
    except RuntimeError as exc:
        fail_with_message(str(exc))

    template = deployment.get("spec", {}).get("template")
    if not template:
        fail_with_message(
            f"Deployment template missing for {component_info.component_name}."
        )

    pod_spec = deepcopy(template.get("spec", {}))
    if not pod_spec.get("containers"):
        fail_with_message(
            f"No containers found for {component_info.component_name} deployment template."
        )

    container_name, current_image = extract_deployment_container_image(
        deployment, component_info
    )
    container = next(
        (
            c
            for c in pod_spec["containers"]
            if isinstance(c, dict) and c.get("name") == container_name
        ),
        None,
    )
    if container is None:
        fail_with_message(
            f"Container '{container_name}' not found in the {component_info.component_name} deployment template."
        )

    if component_info.requested_tag:
        container["image"] = build_target_image_for_component(
            current_image, component_info
        )

    _set_env_value(container, ENABLED_ENV_KEY, "true")
    _set_env_value(container, MODE_ENV_KEY, mode)

    # The job never starts the http server, so it must not be health checked or drained.
    for entry in pod_spec["containers"]:
        for key in ("livenessProbe", "readinessProbe", "startupProbe", "lifecycle"):
            entry.pop(key, None)

    pod_spec["restartPolicy"] = "Never"

    # Deliberately not reusing the deployment pod labels, they would make the
    # image-api service route traffic to this pod.
    labels = {"app": job_name, "ndla-job": "image-variant-generation"}
    annotations: dict[str, Any] = deepcopy(
        template.get("metadata", {}).get("annotations", {}) or {}
    )

    return {
        "apiVersion": "batch/v1",
        "kind": "Job",
        "metadata": {
            "name": job_name,
            "namespace": component_info.namespace,
            "labels": labels,
        },
        "spec": {
            "backoffLimit": 0,
            "completions": 1,
            "parallelism": 1,
            "ttlSecondsAfterFinished": 31536000,
            "template": {
                "metadata": {"labels": labels, "annotations": annotations},
                "spec": pod_spec,
            },
        },
    }


def _report_job_result(
    jobs: Jobs, job_name: str, namespace: str, timeout_seconds: int = 120
) -> None:
    deadline = time.monotonic() + timeout_seconds
    while True:
        try:
            status = jobs.get_job(job_name, namespace=namespace).get("status", {})
        except (subprocess.CalledProcessError, RuntimeError) as exc:
            warning_message(f"Could not read status of job '{job_name}': {exc}")
            return

        if status.get("succeeded"):
            milestone_message(f"Job '{job_name}' completed successfully.")
            return
        if status.get("failed"):
            fail_with_message(f"Job '{job_name}' failed.")
        if time.monotonic() >= deadline:
            warning_message(
                f"Job '{job_name}' has not finished yet, giving up waiting."
            )
            return

        time.sleep(2)


class ImageVariants(Command):
    def start(self) -> None:
        environment = self.args.environment
        mode = self.args.mode
        version = expand_commit_tag(COMPONENT_NAME, self.args.version)
        component_info = ComponentInfo(environment, COMPONENT_NAME, version)
        job_name = self.args.name or (
            f"{COMPONENT_NAME}-variant-generation-{random_string(5).lower()}"
        )

        kubectl = Kubectl(environment)
        manifest = _build_job_manifest(kubectl, component_info, job_name, mode)

        milestone_message(
            f"Starting standalone image variant generation in '{mode}' mode "
            f"as job '{job_name}' in '{environment}'."
        )
        if not kubectl.apply(manifest):
            fail_with_message(f"Failed to create job '{job_name}'.")

        if self.args.no_follow:
            info_message(
                f"Follow the job with: "
                f"kubectl --context {environment} -n {component_info.namespace} logs -f job/{job_name}"
            )
            return

        jobs = Jobs(environment)
        try:
            jobs.follow_logs(job_name, namespace=component_info.namespace)
        except subprocess.CalledProcessError as exc:
            warning_message(f"Failed to stream logs of job '{job_name}': {exc}")

        _report_job_result(jobs, job_name, component_info.namespace)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = ImageVariants.help()
        parser.epilog = f"""Examples:
        $ {parser.prog} test MissingOnly # Generate the variants that are missing for images in test.
        $ {parser.prog} staging ReplaceAll # Regenerate every variant for all images in staging.
        """
        parser.formatter_class = argparse.RawDescriptionHelpFormatter

        env_arg = parser.add_argument("environment", help="Environment")
        env_arg.completer = lambda **kwargs: env_folders(include_local=True)  # type: ignore[attr-defined]
        parser.add_argument(
            "mode",
            type=_normalize_mode,
            choices=AVAILABLE_MODES,
            help="Which images to generate variants for.",
        )
        parser.add_argument(
            "--version",
            help="Version of image-api to run, defaults to the version deployed in the environment.",
        )
        parser.add_argument(
            "--name",
            help="Name of the kubernetes job, defaults to a generated unique name.",
        )
        parser.add_argument(
            "--no-follow",
            action="store_true",
            default=False,
            help="Create the job and exit instead of streaming its logs.",
        )

    @staticmethod
    def help() -> str:
        return (
            "Run standalone image variant generation for image-api as a kubernetes job."
        )
