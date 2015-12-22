#!/usr/bin/env python
# coding:utf-8

import environment_settings as settings
import os
import fabric
import requests
from ndla_utils import autocomplete, get_available_environments, load_properties_file, get_components_for_environment, get_host_address


def index(args):
    print "indexing %s in %s" % (args.component, args.environment)
    environment_dir = os.path.join(settings.environments_path, args.environment)
    properties = load_properties_file(os.path.join(environment_dir, "%s.properties" % args.component))
    url = "http://%s:%s/admin/index" % (get_host_address(args.environment, properties), properties.HOST_BIND_PORT)

    if args.environment == "local":
        print requests.post(url).text
    else:
        with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('output','running'):
            print fabric.api.run("curl -XPOST %s" % url)


def get_available_components(args):
    def property_file_has_property(environment, component, property):
        environment_dir = os.path.join(settings.environments_path, environment)
        properties = load_properties_file(os.path.join(environment_dir, component + ".properties"))
        return property in properties

    available_components = get_components_for_environment(args.environment)
    indexable_components = filter(lambda x: property_file_has_property(args.environment, x, "SEARCH_CLUSTER_NAME"), available_components)

    return " ".join(indexable_components)


def main(main_args):
    args = autocomplete(args=main_args[1:],
                        description="""Index all resources of a component for the given environment.""",
                        arg_acquisition_methods=[("environment", lambda x: get_available_environments()),
                                                 ("component", get_available_components)])

    # if this program call was for auto-completion purposes, exit program now.
    if args.complete:
        exit(0)

    index(args)

if __name__ == '__main__':
    main(sys.argv[1:])
