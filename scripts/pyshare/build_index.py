#!/usr/bin/env python
# coding:utf-8
import argparse

from componentinfo import ComponentInfo
from ndla_utils import get_components_for_environment, component_has_env_variable, get_host_address, get_bind_port, api_run, env_folders, autocomplete


def _index(component_info):
    print "Indexing %s in %s" % (component_info.component, component_info.environment)
    host_address = get_host_address(component_info)
    bind_port = get_bind_port(component_info.component, component_info.environment)
    print api_run(component_info, "curl -XPOST http://%s:%s/intern/index" % (host_address, bind_port))


def _get_available_components():
    return filter(lambda x: component_has_env_variable(x, 'test', "SEARCH_INDEX"), get_components_for_environment('test'))


def main(main_args):
    components = _get_available_components()
    environments = env_folders()

    def parse_args(args):
        prog = "ndla index"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Index all resources of a component for the given environment.",
            epilog="""Example:
        $ {prog} <environment> <component> Index resources of component in environment.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('environment', help="Environment")
        parser.add_argument('component', help="Component")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print ' '.join(autocomplete(main_args[1:], {1: environments, 2: components}))
    else:
        args = parse_args(main_args[1:])
        _index(ComponentInfo(args.environment, args.component, None))


if __name__ == '__main__':
    main(sys.argv[1:])
