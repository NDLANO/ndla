import argparse
from os import path
from typing import Optional

from ruamel import yaml

from ... import ndla_settings as settings
from ...ApiClients.InternApiIndexClient import InternApiIndexClient
from ...command import Command
from ...componentinfo import ComponentInfo
from ...deploy import get_helm_chart_version
from ...helm import Helm
from ...ndla_utils import (
    confirm,
    environment_state_path,
    error_message,
    fail_with_message,
    get_all_local_components,
    get_local_bind_port,
    info_message,
    milestone_message,
    random_string,
    warning_message,
)


def get_version_from_environment(
    helm_cli: Helm, component_info: ComponentInfo
) -> ComponentInfo:
    release = helm_cli.get_release(component_info.component_name)
    try:
        found_version = release[0]["app_version"]
    except (IndexError, KeyError):
        found_version = None
        warning_message("Could not find release version in environment...")
        if not confirm("Continue using latest version?", default=False):
            fail_with_message("Quitting...")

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


def _index(
    component_info: ComponentInfo,
    spawn_new_instance: bool,
    get_version_from_env: bool,
    delete: bool,
    search_server: Optional[str],
    num_shards: Optional[int],
    selected_index: Optional[str],
) -> None:
    milestone_message(
        f"Indexing {component_info.component_name} in '{component_info.environment}' environment..."
    )

    helm_cli = None
    release_name = None

    if component_info.environment in settings.local_environments:
        info_message("Using deployed version when running locally...")
        pod_to_forward = component_info.component_name
    else:
        helm_cli = Helm(component_info.environment)

        if get_version_from_env:
            component_info = get_version_from_environment(helm_cli, component_info)

        if spawn_new_instance:
            release_name = f"tmp-{component_info.component_name}-indexjob-{random_string(5).lower()}"
            pod_to_forward = f"{component_info.component_name}-{release_name}"

            chart_version = get_helm_chart_version(
                component_info.environment,
                component_info.component_name,
                component_info.tag,
            )

            application_specific = {
                "search-api": {
                    "javaOpts": "-Xmx12G",
                    "resources.limits.memory": "13Gi",
                    "resources.requests.memory": "13Gi",
                }
            }

            deploy_values = {
                "standaloneDeployment": "true",
                "resources.limits.cpu": "3",
                **application_specific.get(component_info.component_name, {}),
            }
            if search_server:
                deploy_values["extraEnvs[0].name"] = "SEARCH_SERVER"
                deploy_values["extraEnvs[0].value"] = search_server

            helm_cli.install(
                component_info=component_info,
                version=chart_version,
                name=release_name,
                values=deploy_values,
            )
        else:
            pod_to_forward = component_info.component_name

    try:
        with InternApiIndexClient(
            component_info.environment,
            pod_to_forward,
            get_local_bind_port(component_info),
        ) as client:
            if client.tunnel:
                milestone_message(
                    f"Forwarding {client.tunnel.pod_name}:{client.tunnel.remote_port} -> {client.tunnel.local_bind_address}:{client.tunnel.local_bind_port}..."
                )
                info_message(
                    f"See 'ndla logs {component_info.environment} {client.tunnel.pod_name}' to monitor logs..."
                )

            elif component_info.environment == settings.local_environment:
                info_message(
                    f"See 'docker logs {component_info.component_name} -f' to monitor logs..."
                )

            response = client.index(delete, num_shards, selected_index)
            if response.status_code != 200:
                error_message(
                    "Failed to index '{}'. \nStatus code = '{}'\nMessage = {}".format(
                        component_info.component_name,
                        response.status_code,
                        response.text,
                    )
                )
            else:
                milestone_message(response.text)
    finally:
        if release_name:
            if not helm_cli:
                raise Exception("helm_cli was not initialized, this is a bug.")
            helm_cli.uninstall(release_name)


def _get_available_components() -> list[str]:
    local_environment_dir = environment_state_path(settings.local_environment)
    with open(
        path.join(local_environment_dir, settings.local_docker_config_file)
    ) as stream:
        yamlcontent = yaml.safe_load(stream)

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
            _index(
                ComponentInfo(self.args.environment, component, self.args.version),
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
        parser.epilog = """Example:
        $ {prog} <action> <environment> <component> Index resources of component in environment.
        """.format(prog=parser.prog)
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
