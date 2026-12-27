"""Run a standalone job of an NDLA API, which runs to completion instead of starting the http server.

The API selects which job to run from the `STANDALONE_JOB` environment variable.
"""

import os
import subprocess
import time
from collections.abc import Mapping
from copy import deepcopy
from typing import Any

import docker
from docker.errors import NotFound

from .componentinfo import ComponentInfo
from .deploy_helpers.images import (
    build_target_image_for_component,
    extract_deployment_container_image,
)
from .deploy_helpers.local import (
    build_snapshot_component,
    component_tag_key,
    fetch_and_load_component,
    get_remote_image_name,
    preload_k3d_image,
)
from .kubectl import Jobs, Kubectl
from .ndla_utils import (
    fail_with_message,
    info_message,
    milestone_message,
    random_string,
    warning_message,
)

ENV_KEY = "STANDALONE_JOB"
DEFAULT_TTL_SECONDS = 7 * 24 * 60 * 60
JOB_POLL_INTERVAL_SECONDS = 5
MAX_JOB_STATUS_ERRORS = 5

type Resources = Mapping[str, Mapping[str, str]]


def default_job_name(component_name: str, standalone_job: str) -> str:
    return f"{component_name}-{standalone_job}-{random_string(5).lower()}"


def _set_env_value(container: dict[str, Any], name: str, value: str) -> None:
    env_list = container.setdefault("env", [])
    for env in env_list:
        if env.get("name") == name:
            env["value"] = value
            env.pop("valueFrom", None)
            return
    env_list.append({"name": name, "value": value})


def build_job_manifest(
    kubectl: Kubectl,
    component_info: ComponentInfo,
    job_name: str,
    standalone_job: str,
    env: Mapping[str, str] | None = None,
    resources: Resources | None = None,
    ttl_seconds_after_finished: int = DEFAULT_TTL_SECONDS,
) -> dict[str, Any]:
    """Derive a one-shot Job from the component's deployment running in the environment.

    `resources` are merged into the container's `limits` and `requests`.
    """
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
    info_message(f"Using image '{container['image']}'.")

    _set_env_value(container, ENV_KEY, standalone_job)
    # Same service name as the CronJob in infra/catalog/modules/kubernetes/deployment
    _set_env_value(
        container,
        "OTEL_SERVICE_NAME",
        f"{component_info.component_name}-{standalone_job}-job",
    )
    for name, value in (env or {}).items():
        _set_env_value(container, name, value)

    for kind, values in (resources or {}).items():
        container.setdefault("resources", {}).setdefault(kind, {}).update(values)

    # The job never starts the http server, so it must not be health checked or drained.
    for entry in pod_spec["containers"]:
        for key in ("livenessProbe", "readinessProbe", "startupProbe", "lifecycle"):
            entry.pop(key, None)

    pod_spec["restartPolicy"] = "Never"

    # Deliberately not reusing the deployment pod labels, they would make the
    # component's service route traffic to this pod.
    labels = {
        "app": job_name,
        "ndla-job": f"{component_info.component_name}-{standalone_job}",
    }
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
            "ttlSecondsAfterFinished": ttl_seconds_after_finished,
            "template": {
                "metadata": {"labels": labels, "annotations": annotations},
                "spec": pod_spec,
            },
        },
    }


def docker_run_command(
    component_info: ComponentInfo,
    container_name: str,
    standalone_job: str,
    env: Mapping[str, str] | None = None,
    detach: bool = False,
) -> list[str]:
    env_args = [
        arg
        for name, value in {ENV_KEY: standalone_job, **(env or {})}.items()
        for arg in ("-e", f"{name}={value}")
    ]
    return [
        "docker",
        "compose",
        "-f",
        component_info.all_compose_file,
        "run",
        "--rm",
        *(["--detach"] if detach else []),
        "--no-deps",
        "--name",
        container_name,
        *env_args,
        component_info.component_name,
    ]


def _running_container_tag(container_name: str) -> str:
    try:
        container = docker.from_env(version="auto").containers.get(container_name)
    except NotFound:
        fail_with_message(
            f"Found no '{container_name}' container, deploy it first or pass a version."
        )
    image = str(container.attrs.get("Config", {}).get("Image", ""))
    if ":" not in image:
        fail_with_message(
            f"Could not determine the tag of the '{container_name}' container image '{image}'."
        )
    return image.rsplit(":", 1)[-1]


def _run_in_docker(
    component_info: ComponentInfo,
    container_name: str,
    standalone_job: str,
    env: Mapping[str, str] | None,
    follow: bool,
) -> bool:
    component_name = component_info.component_name
    if not component_info.requested_tag:
        tag_env = {
            component_tag_key(component_name): _running_container_tag(component_name)
        }
    elif component_info.is_snapshot_tag():
        tag_env = build_snapshot_component(component_info)
    else:
        tag_env = fetch_and_load_component(component_info)

    milestone_message(
        f"Starting standalone job '{standalone_job}' of {component_name} "
        f"as container '{container_name}' in '{component_info.environment}'."
    )
    command = docker_run_command(
        component_info, container_name, standalone_job, env, detach=not follow
    )
    if subprocess.call(command, env={**os.environ, **tag_env}) != 0:
        return False
    if not follow:
        info_message(f"Follow the job with: docker logs -f {container_name}")
    return True


def _load_k3d_image(component_info: ComponentInfo) -> None:
    component_name = component_info.component_name
    if component_info.is_snapshot_tag():
        build_snapshot_component(component_info)
        image = f"ndla/{component_name}:{component_info.tag}"
    else:
        fetch_and_load_component(component_info)
        image = get_remote_image_name(component_name, component_info.tag)
    preload_k3d_image(image, component_info)


def _wait_for_job_result(
    jobs: Jobs, job_name: str, namespace: str, logs_command: str
) -> bool | None:
    """Block until the job has finished and return whether it succeeded.

    Returns None if the job status could not be read several times in a row.
    """
    polls = 0
    errors = 0
    while True:
        try:
            status = jobs.get_job(job_name, namespace=namespace).get("status", {})
        except (subprocess.CalledProcessError, RuntimeError) as exc:
            errors += 1
            warning_message(f"Could not read status of job '{job_name}': {exc}")
            if errors >= MAX_JOB_STATUS_ERRORS:
                return None
        else:
            errors = 0
            if status.get("succeeded"):
                return True
            if status.get("failed"):
                return False
            if polls == 1:
                info_message(
                    f"Job '{job_name}' is still running, waiting for it to finish. "
                    f"Follow it with: {logs_command}"
                )

        polls += 1
        time.sleep(JOB_POLL_INTERVAL_SECONDS)


def run_job(
    component_info: ComponentInfo,
    standalone_job: str,
    *,
    job_name: str | None = None,
    env: Mapping[str, str] | None = None,
    resources: Resources | None = None,
    ttl_seconds_after_finished: int = DEFAULT_TTL_SECONDS,
    follow: bool = True,
) -> bool:
    """Run `standalone_job` with the component's image and configuration.

    Runs a kubernetes Job derived from the component's deployment, or a container from the docker compose file
    in the local docker environment. Uses the deployed version unless `component_info` requests a version.

    With `follow`, blocks until the job has finished and returns whether it succeeded. Otherwise returns
    once the job has been started.
    """
    environment = component_info.environment
    job_name = job_name or default_job_name(
        component_info.component_name, standalone_job
    )

    if component_info.is_docker_env():
        return _run_in_docker(component_info, job_name, standalone_job, env, follow)

    if component_info.is_k3d_env() and component_info.requested_tag:
        _load_k3d_image(component_info)

    kubectl = Kubectl(environment)
    namespace = component_info.namespace
    manifest = build_job_manifest(
        kubectl,
        component_info,
        job_name,
        standalone_job,
        env=env,
        resources=resources,
        ttl_seconds_after_finished=ttl_seconds_after_finished,
    )

    milestone_message(
        f"Starting standalone job '{standalone_job}' of {component_info.component_name} "
        f"as job '{job_name}' in '{environment}'."
    )
    if not kubectl.apply(manifest):
        fail_with_message(f"Failed to create job '{job_name}'.")

    logs_command = (
        f"kubectl --context {environment} -n {namespace} logs -f job/{job_name}"
    )
    if not follow:
        info_message(f"Follow the job with: {logs_command}")
        return True

    info_message(
        f"Stopping the log stream does not stop the job, delete it with: "
        f"kubectl --context {environment} -n {namespace} delete job/{job_name}"
    )
    jobs = Jobs(environment)
    try:
        jobs.follow_logs(job_name, namespace=namespace)
    except subprocess.CalledProcessError as exc:
        warning_message(f"Failed to stream logs of job '{job_name}': {exc}")

    match _wait_for_job_result(jobs, job_name, namespace, logs_command):
        case True:
            milestone_message(f"Job '{job_name}' completed successfully.")
            return True
        case False:
            warning_message(f"Job '{job_name}' failed.")
            return False
        case None:
            warning_message(
                f"Could not determine the result of job '{job_name}', follow it with: {logs_command}"
            )
            return False
