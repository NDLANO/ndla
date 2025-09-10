#!/usr/bin/env python
from argparse import ArgumentParser
from typing import Tuple, Dict, Optional, List, Any, cast
from ruamel import yaml

from ..command import Command
from .. import ndla_settings as settings
from ..ndla_utils import fail_with_message


def __parse_env_str(string: str) -> Tuple[str, str]:
    s = string.split("=")
    if len(s) < 2:
        return string, ""

    key = s[0]
    value = "=".join(s[1:])
    return key, value


PORT_MAPPING = {
    "article-api": "1337",
    "image-api": "1338",
    "search-api": "1339",
    "learningpath-api": "1340",
    "draft-api": "1341",
    "audio-api": "1342",
    "frontpage-api": "1345",
    "oembed-proxy": "1346",
    "concept-api": "1347",
    "myndla-api": "1348",
    "taxonomy-api": "1349",
}


def __get_port(component_name: str, component_yaml: dict[Any, Any]) -> Optional[str]:
    port = PORT_MAPPING.get(component_name)
    if port:
        return port

    yaml_port = next(iter(component_yaml.get("ports", [])), None)
    if yaml_port:
        split = yaml_port.split(":")
        if len(split) > 0:
            return cast(str, split[0])
    return None


def __parse_environment(
    env: Dict[str, str], component_name: str, component_yaml: Dict[Any, Any]
) -> Dict[str, str]:
    port = __get_port(component_name, component_yaml)
    if port:
        env["APPLICATION_PORT"] = port

    if "META_SERVER" in env:
        env["META_SERVER"] = "localhost"

    if "SEARCH_SERVER" in env:
        env["SEARCH_SERVER"] = "http://localhost:9200/"

    return env


def get_all_components() -> list[str]:
    yml = yaml.safe_load(open(settings.local_docker_config_file, "r"))
    return [x for x in list(yml["services"].keys())]


def get_environment_for_component(component: str, skip_parsing: bool) -> Dict[str, str]:
    yml = yaml.safe_load(open(settings.local_docker_config_file, "r"))
    comp_info = yml["services"].get(component, None)
    if not comp_info:
        fail_with_message(
            f"Could not find component in {settings.local_docker_config_file}"
        )

    variables: List[str] = comp_info.get("environment", [])
    environment: Dict[str, str] = {}
    for var_str in variables:
        key, value = __parse_env_str(var_str)
        environment[key] = value

    if not skip_parsing:
        return __parse_environment(environment, component, comp_info)

    return environment


def _print_environment(env: Dict[str, str], export: bool) -> None:
    for key, val in env.items():
        if export:
            print("export ", end="")
        print(f"{key}={val}")


class Vars(Command):
    @staticmethod
    def help() -> str:
        return "Prints environment for running provided component locally."

    def start(self) -> None:
        environment_variables = get_environment_for_component(
            self.args.component, self.args.skip_parsing
        )
        _print_environment(environment_variables, self.args.export)

    @staticmethod
    def example(prog: str) -> str:
        return f"$ {prog} article-api"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = Vars.help()

        component_arg = parser.add_argument(
            "component", help="Component to get environment for."
        )
        component_arg.completer = lambda **kwargs: get_all_components()  # type: ignore[attr-defined]
        parser.add_argument(
            "-s",
            "--skip-parsing",
            action="store_true",
            help="Skips the parsing which adds port number and localhost stuff.",
        )
        parser.add_argument(
            "-e",
            "--export",
            action="store_true",
            help="Adds the export flag to the output. Useful if pasting to a terminal.",
        )
