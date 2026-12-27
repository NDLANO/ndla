import argparse

from ...ApiClients.InternApiIndexClient import InternApiIndexClient
from ...command import Command
from ...componentinfo import ComponentInfo
from ...ndla_utils import env_folders, error_message, milestone_message
from ...onepassword.files import local_docker_config_file


def _local_bind_port(component_name: str) -> int:
    yamlcontent = local_docker_config_file.yaml_content
    return int(yamlcontent["services"][component_name]["ports"][0].split(":")[0])


class DeleteIndexes(Command):
    def start(self) -> None:
        for component in self.args.component:
            component_info = ComponentInfo(self.args.environment, component, None)
            milestone_message(
                f"Deleting indexes of {component} in '{component_info.environment}' environment..."
            )
            local_bind_port = (
                _local_bind_port(component) if component_info.is_docker_env() else 0
            )
            with InternApiIndexClient(
                component_info.environment, component, local_bind_port
            ) as client:
                response = client.delete_indexes()
            if response.status_code != 200:
                error_message(
                    f"Failed to delete indexes of '{component}'.\n"
                    f"Status code = '{response.status_code}'\n"
                    f"Message = {response.text}"
                )
            else:
                milestone_message(response.text)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = DeleteIndexes.help()
        env_arg = parser.add_argument("environment", help="Environment")
        env_arg.completer = lambda **kwargs: env_folders(include_local=True)  # type: ignore[attr-defined]
        parser.add_argument("component", help="Component", nargs="+")

    @staticmethod
    def help() -> str:
        return (
            "Delete all indexes for the given component in the specified environment."
        )
