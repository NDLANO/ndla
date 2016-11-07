#!/usr/bin/env python
# coding:utf-8


from ndla_utils import autocomplete2, get_available_environments, get_components_for_environment, component_has_env_variable, \
    get_host_address, get_bind_port, api_run
from componentinfo import ComponentInfo


def index(component_info):
    print "Indexing %s in %s" % (component_info.component, component_info.environment)
    host_address = get_host_address(component_info)
    bind_port = get_bind_port(component_info.component, component_info.environment)
    print api_run(component_info, "curl -XPOST http://%s:%s/intern/index" % (host_address, bind_port))


def get_available_components(args):
    env = "test" if args.environment == "local" else args.environment
    return " ".join(filter(
        lambda x:
        component_has_env_variable(x, env, "SEARCH_INDEX"),
        get_components_for_environment(env)))


def main(main_args):
    args = autocomplete2(args=main_args[1:],
                        description="""Index all resources of a component for the given environment.""",
                        arg_acquisition_methods=[("environment", lambda x: get_available_environments()),
                                                 ("component", get_available_components)])

    if args.complete:
        exit(0)

    index(ComponentInfo(args.environment, args.component, None))

if __name__ == '__main__':
    main(sys.argv[1:])
