#!/usr/bin/env python
# coding:utf-8


from ndla_utils import autocomplete2, get_available_environments, get_components_for_environment, component_has_env_variable, \
    get_host_address_for_deployment, get_bind_port, api_run
from deployment import Deployment


def index(deployment):
    print "Indexing %s in %s" % (deployment.component, deployment.environment)
    host_address = get_host_address_for_deployment(deployment)
    bind_port = get_bind_port(deployment.component, deployment.environment)
    print api_run(deployment, "curl -XPOST http://%s:%s/admin/index" % (host_address, bind_port))


def get_available_components(args):
    return " ".join(filter(
        lambda x:
        component_has_env_variable(x, args.environment, "SEARCH_INDEX"),
        get_components_for_environment(args.environment)))


def main(main_args):
    args = autocomplete2(args=main_args[1:],
                        description="""Index all resources of a component for the given environment.""",
                        arg_acquisition_methods=[("environment", lambda x: get_available_environments()),
                                                 ("component", get_available_components)])

    if args.complete:
        exit(0)

    index(Deployment(args.environment, args.component, None))

if __name__ == '__main__':
    main(sys.argv[1:])
