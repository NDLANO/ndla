#!/usr/bin/env python
# coding:utf-8
import os
import argparse
import sys
from typing import Optional, List, Dict, Tuple, Any
from ruamel import yaml

from .ndla_utils import \
    get_all_chart_components, \
    get_all_local_components, \
    milestone_message, \
    warning_message, \
    fail_with_message, \
    get_component_in_current_dir, \
    env_folders, \
    autocomplete, \
    run_local, \
    cd, \
    check_deploy_branch, \
    info_message, \
    confirm, \
    environment_is_correctly_set_up, \
    error_message, \
    get_selection

from . import ndla_settings as settings

def __parse_env_str(string: str) -> Tuple[str, str]:
    s = string.split('=')
    if len(s) < 2:
        return string, ''
    
    key = s[0]
    value = "=".join(s[1:])
    return key, value

PORT_MAPPING = {
    'article-api': '1337',
    'image-api': '1338',
    'search-api': '1339',
    'learningpath-api': '1340',
    'draft-api': '1341',
    'audio-api': '1342',
    'frontpage-api': '1345',
    'oembed-proxy': '1346',
    'concept-api': '1347'
}

def __get_port(component_name: str, component_yaml: Dict) -> Optional[str]:
    port = PORT_MAPPING.get(component_name)
    if port:
        return port

    yaml_port = next(iter(component_yaml.get('ports', [])), None)
    if yaml_port:
        split = yaml_port.split(':')
        if len(split) > 0:
            return split[0]
    return None


def __parse_environment(env: Dict[str, str], component_name: str, component_yaml: Dict) -> Dict[str, str]:
    port = __get_port(component_name, component_yaml)
    if port:
        env['APPLICATION_PORT'] = port

    env['SEARCH_SERVER'] = 'http://localhost:9200/'
    env['META_SERVER'] = 'localhost'

    return env


def get_environment_for_component(component: str, skip_parsing: bool) -> Dict[str, str]:
    yml = yaml.safe_load(open(settings.local_docker_config_file, "r"))
    comp_info = yml['services'].get(component, None)
    if not comp_info:
        fail_with_message(f"Could not find component in {settings.local_docker_config_file}")

    variables: List[str] = comp_info.get('environment', [])
    environment: Dict[str, str] = {}
    for var_str in variables:
        key, value = __parse_env_str(var_str)
        environment[key] = value

    if not skip_parsing:
        return __parse_environment(environment, component, comp_info)

    return environment

def __print_environment(env: Dict[str, str], export: bool) -> None:
    for key, val in env.items():
        if export:
            print("export ", end="")
        print(f"{key}={val}")


def main(main_args):
    components = get_all_local_components()
    environments = env_folders()

    def parse_args(args):
        prog = "ndla env"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Get base environment variables for component.",
            epilog="""Example:
        $ {prog} article-api
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('component', help="Component to get environment for.")
        parser.add_argument('-s', '--skip-parsing', action="store_true", help="Skips the parsing which adds port number and localhost stuff.")
        parser.add_argument('-e', '--export', action="store_true", help="Adds the export flag to the output. Useful if pasting to a terminal.")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print(' '.join(autocomplete(main_args[1:], {1: component})))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        environment_variables = get_environment_for_component(args.component, args.skip_parsing)
        __print_environment(environment_variables, args.export)


if __name__ == '__main__':
    main(sys.argv[1:])
