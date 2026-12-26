import argparse
import subprocess
from copy import deepcopy
from typing import Any

from ... import ndla_settings as settings
from ...ApiClients.InternApiIndexClient import InternApiIndexClient
from ...command import Command
from ...componentinfo import ComponentInfo
from ...deploy_helpers.commit_tags import expand_commit_tag
from ...deploy_helpers.images import (
    build_target_image_for_component,
    extract_deployment_container_image,
)
from ...deploy_helpers.local import (
    build_snapshot_component,
    fetch_and_load_component,
    get_remote_image_name,
    preload_k3d_image,
)
from ...kubectl import Kubectl
from ...ndla_utils import (
    confirm,
    error_message,
    fail_with_message,
    get_all_local_components,
    info_message,
    milestone_message,
    random_string,
    warning_message,
)
from ...onepassword.files import local_docker_config_file

MONOLITH = "monolith"

# The apis `ndla index build <environment> monolith` indexes
INDEXED_APIS = [
    "article-api",
    "audio-api",
    "concept-api",
    "draft-api",
    "image-api",
    "learningpath-api",
    "search-api",
]


def get_local_bind_port(component_name: str) -> int:
    yamlcontent = local_docker_config_file.yaml_content
    return int(yamlcontent["services"][component_name]["ports"][0].split(":")[0])


def _runs_in_monolith(kubectl: Kubectl, component_info: ComponentInfo) -> bool:
    """Whether the monolith is deployed in place of the component."""
    try:
        deployments = kubectl.list_deployments(namespace=component_info.namespace)
    except subprocess.CalledProcessError as exc:
        kubectl.fail_from_kubectl(exc)

    names = {deployment.get("metadata", {}).get("name") for deployment in deployments}
    return component_info.component_name not in names and MONOLITH in names


def get_version_from_environment(component_info: ComponentInfo) -> ComponentInfo:
    kubectl = Kubectl(component_info.environment)
    namespace = component_info.namespace

    try:
        deployment = kubectl.get_deployment(
            component_info.component_name, namespace=namespace
        )
    except subprocess.CalledProcessError as exc:
        kubectl.fail_from_kubectl(exc)
    except RuntimeError as exc:
        fail_with_message(str(exc))

    containers = (
        deployment.get("spec", {})
        .get("template", {})
        .get("spec", {})
        .get("containers", [])
    )
    if not containers:
        fail_with_message(
            f"No containers found in deployment {component_info.component_name}."
        )

    container = next(
        (
            c
            for c in containers
            if c.get("name") == component_info.component_name and isinstance(c, dict)
        ),
        containers[0],
    )
    image = container.get("image")
    if not image:
        warning_message("Could not determine running image version from environment...")
        if not confirm("Continue using latest version?", default=False):
            fail_with_message("Quitting...")
        return component_info

    if ":" in image:
        found_version = image.rsplit(":", 1)[-1]
    else:
        found_version = None

    if found_version:
        milestone_message(
            f"Using version from environment '{found_version}' for indexing process..."
        )
        component_info._tag = found_version
    else:
        milestone_message(
            f"Using version '{component_info.tag}' for indexing process..."
        )

    return component_info


def _set_env_value(container: dict[str, Any], name: str, value: str) -> None:
    env_list = container.setdefault("env", [])
    for env in env_list:
        if env.get("name") == name:
            env["value"] = value
            return
    env_list.append({"name": name, "value": value})


def _build_index_pod_manifest(
    kubectl: Kubectl,
    component_info: ComponentInfo,
    pod_name: str,
    search_server: str | None,
    monolith_apis: list[str],
) -> dict[str, Any]:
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
        pod_spec["containers"][0],
    )
    if not isinstance(container, dict):
        fail_with_message(
            f"Unexpected container definition for deployment {component_info.component_name}."
        )
    if component_info.tag:
        container["image"] = build_target_image_for_component(
            current_image, component_info
        )
    resources = container.setdefault("resources", {})
    limits = resources.setdefault("limits", {})
    requests = resources.setdefault("requests", {})

    if not component_info.is_k3d_env():
        limits["cpu"] = "3"
        if component_info.component_name == "search-api":
            limits["memory"] = "13Gi"
            requests["memory"] = "13Gi"

    if search_server:
        _set_env_value(container, "SEARCH_SERVER", search_server)

    if monolith_apis:
        _set_env_value(container, "MONOLITH_APPS", ",".join(monolith_apis))

    metadata = template.get("metadata", {})
    annotations: dict[str, Any] = deepcopy(metadata.get("annotations", {}) or {})

    manifest: dict[str, Any] = {
        "apiVersion": "v1",
        "kind": "Pod",
        "metadata": {
            "name": pod_name,
            "namespace": component_info.namespace,
            "labels": {
                "index-job-component-name": component_info.component_name,
                "index-job": "true",
            },
            "annotations": annotations,
        },
        "spec": pod_spec,
    }

    return manifest


def _create_temporary_index_pod(
    kubectl: Kubectl,
    component_info: ComponentInfo,
    search_server: str | None,
    monolith_apis: list[str],
) -> tuple[str, dict[str, Any]]:
    pod_name = (
        f"tmp-{component_info.component_name}-indexjob-{random_string(5).lower()}"
    )
    manifest = _build_index_pod_manifest(
        kubectl, component_info, pod_name, search_server, monolith_apis
    )

    info_message(f"Creating temporary pod '{pod_name}' for indexing...")
    if not kubectl.apply(manifest):
        fail_with_message(f"Failed to create temporary pod '{pod_name}'.")

    try:
        kubectl.wait_for_pod_ready(
            pod_name, timeout="600s", namespace=component_info.namespace
        )
    except subprocess.CalledProcessError as exc:
        kubectl.delete(manifest)
        kubectl.fail_from_kubectl(exc)

    return pod_name, manifest


def _index(
    component_info: ComponentInfo,
    spawn_new_instance: bool,
    get_version_from_env: bool,
    delete: bool,
    search_server: str | None,
    num_shards: int | None,
    selected_index: str | None,
) -> None:
    apis = [component_info.component_name]
    in_monolith = component_info.component_name == MONOLITH
    if in_monolith:
        if selected_index:
            fail_with_message("'--selected-index' needs a specific api to index.")
        apis = INDEXED_APIS

    milestone_message(
        f"Indexing {component_info.component_name} in '{component_info.environment}' environment..."
    )

    kubectl: Kubectl | None = None
    pod_manifest: dict[str, Any] | None = None
    temp_pod_name: str | None = None

    if component_info.is_local_env() and not component_info.is_k3d_env():
        info_message("Using deployed version when running locally...")
        pod_to_forward = component_info.component_name
    else:
        kubectl = Kubectl(component_info.environment)

        if not in_monolith and _runs_in_monolith(kubectl, component_info):
            in_monolith = True
            info_message(
                f"{component_info.component_name} runs in the monolith, using that..."
            )
            component_info = ComponentInfo(
                component_info.environment, MONOLITH, component_info.requested_tag
            )

        if get_version_from_env:
            component_info = get_version_from_environment(component_info)

        if spawn_new_instance and component_info.is_k3d_env():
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

        if spawn_new_instance:
            temp_pod_name, pod_manifest = _create_temporary_index_pod(
                kubectl, component_info, search_server, apis if in_monolith else []
            )
            pod_to_forward = temp_pod_name
        else:
            if search_server:
                warning_message(
                    "Ignoring '--search-server' when reusing the existing deployment."
                )
            pod_to_forward = component_info.component_name

    try:
        for api in apis:
            local_port = get_local_bind_port(api)
            with InternApiIndexClient(
                component_info.environment,
                pod_to_forward,
                local_port,
                # In the monolith, the apis listen on the ports they have locally
                dest_port=local_port if in_monolith else 80,
            ) as client:
                if client.tunnel:
                    milestone_message(
                        f"Forwarding {client.tunnel.pod_name}:{client.tunnel.remote_port} -> {client.tunnel.local_bind_address}:{client.tunnel.local_bind_port}..."
                    )
                    info_message(
                        f"See 'ndla logs {component_info.environment} {client.tunnel.pod_name}' to monitor logs..."
                    )

                elif (
                    component_info.environment == settings.local_environment
                    and not in_monolith
                ):
                    info_message(f"See 'docker logs {api} -f' to monitor logs...")

                response = client.index(delete, num_shards, selected_index)
                if response.status_code != 200:
                    error_message(
                        f"Failed to index '{api}'. \nStatus code = '{response.status_code}'\nMessage = {response.text}"
                    )
                else:
                    milestone_message(f"{api}: {response.text}")
    finally:
        if temp_pod_name and kubectl and pod_manifest:
            info_message(f"Deleting temporary pod '{temp_pod_name}'...")
            if not kubectl.delete(pod_manifest):
                warning_message(
                    f"Failed to delete temporary pod '{temp_pod_name}'. Please remove it manually."
                )


def _get_available_components() -> list[str]:
    yamlcontent = local_docker_config_file.yaml_content

    def component_depends_on(component_name: str, dependency_component: str) -> bool:
        component_config = yamlcontent["services"][component_name]
        return (
            "links" in component_config
            and dependency_component in component_config["links"]
        )

    return [
        x
        for x in get_all_local_components()
        if component_depends_on(x, "search-engine")
    ]


class BuildIndex(Command):
    delete = False

    def start(self) -> None:
        if self.args.num_shards and self.args.num_shards.isnumeric():
            num_shards = int(self.args.num_shards)
        else:
            num_shards = None
        for component in self.args.component:
            version = expand_commit_tag(component, self.args.version)
            _index(
                ComponentInfo(self.args.environment, component, version),
                spawn_new_instance=not self.args.existing_container,
                get_version_from_env=not bool(self.args.version),
                delete=self.delete,
                search_server=self.args.search_server,
                num_shards=num_shards,
                selected_index=self.args.selected_index,
            )

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = (
            "Index all resources of a component for the given environment."
        )
        parser.epilog = f"""Example:
        $ {parser.prog} <action> <environment> <component> Index resources of component in environment.
        $ {parser.prog} k3d monolith # Index every api that runs in the monolith.
        """
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument("environment", help="Environment")
        parser.add_argument("component", help="Component", nargs="+")
        parser.add_argument(
            "--existing-container",
            help="Will use existing container for indexing rather than start separate one. This may affect performance of the used container.",
            action="store_true",
            default=False,
        )
        parser.add_argument(
            "--version",
            help="Version of component to start, by default the version already running in the environment is used (Does not work with --existing-container).",
        )
        parser.add_argument(
            "--search-server",
            help="Override search-server url. Useful for doing blue-green deployments of search-components (Must be reachable from within cluster).",
        )
        parser.add_argument("--num-shards", help="number of shards :^)")
        parser.add_argument(
            "--selected-index",
            help="Name of specific index to rebuild, useful in search-api where we have multiple indexes that are expensive to build.",
        )

    @staticmethod
    def help() -> str:
        return "Index all resources of a component for the given environment."
