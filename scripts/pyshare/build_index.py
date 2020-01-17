#!/usr/bin/env python
# coding:utf-8

import argparse
from ruamel import yaml
import sys
from os import path
from . import ndla_settings as settings
from .componentinfo import ComponentInfo
from .ndla_utils import get_all_local_components, get_local_bind_port, env_folders, autocomplete, error_message, \
    milestone_message, \
    environment_state_path, check_deploy_branch
from .ApiClients.InternApiIndexClient import InternApiIndexClient


def _index(component_info, delete=False):
    milestone_message("Indexing %s in %s" % (component_info.component_name, component_info.environment))

    x = InternApiIndexClient(component_info.environment, component_info.component_name,
                             get_local_bind_port(component_info))
    response = x.index(delete)

    if response.status_code != 200:
        error_message("Failed to index {}. Status code = {}, message = {}".format(component_info.component_name,
                                                                                  response.status_code, response.text))
    else:
        milestone_message(response.text)


def _get_available_components():
    local_environment_dir = environment_state_path(settings.local_environment)
    with open(path.join(local_environment_dir, settings.local_docker_config_file)) as stream:
        yamlcontent = yaml.safe_load(stream)

    def component_depends_on(component_name, dependency_component):
        component_config = yamlcontent["services"][component_name]
        return "links" in component_config and dependency_component in component_config["links"]

    return [x for x in get_all_local_components() if component_depends_on(x, "search-engine")]


def main(main_args):
    components = _get_available_components()
    environments = env_folders()

    def parse_args(args):
        actions = ["build", "delete_all"]
        prog = "ndla index"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Index all resources of a component for the given environment.",
            epilog="""Example:
        $ {prog} <action> <environment> <component> Index resources of component in environment.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument("action", choices=actions, help="Build or delete indexes")
        parser.add_argument('environment', help="Environment")
        parser.add_argument('component', help="Component", nargs='+')
        return parser.parse_args(args)

    if '--complete' in main_args:
        print(' '.join(autocomplete(main_args[1:], {1: environments, 2: components})))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        for component in args.component:
            _index(ComponentInfo(args.environment, component, None), delete=args.action == "delete_all")


if __name__ == '__main__':
    main(sys.argv[1:])
