#!/usr/bin/env python
# coding:utf-8

import deploy_settings as settings
import re
import os
import fabric
import requests
from bunch import bunchify
from ndla_utils import autocomplete, load_properties_file


def index(args):
    print "indexing %s in %s" % (args.component, args.environment)
    environment_dir = os.path.join(settings.environments_path, args.environment)
    properties = load_properties_file(os.path.join(environment_dir, "%s.properties" % args.component))
    url = "http://localhost:%s/admin/index" % properties.APPLICATION_PORT

    if args.environment == "local":
        print requests.post(url).text
    else:
        with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('output','running'):
            print fabric.api.run("curl -XPOST %s" % url)

def get_available_environments(args):
    if settings.environments_path == None:
        exit(1)
    return " ".join(os.listdir(settings.environments_path))


def get_available_components(args):
    # Only components containing the property "SEARCH_CLUSTER_NAME" in its .properties file is indexable
    if settings.environments_path == None or not "environment" in args:
        exit(1)
    components_path = os.path.join(settings.environments_path, args.environment)
    dir_contents = os.listdir(components_path)

    # find all files matching '*.properties' in specified environment folder
    available_components_pattern = re.compile(r'(^([a-zA-Z0-9-]+).properties$)')
    available_components = [c for c in dir_contents if available_components_pattern.match(c)]

    def property_file_has_property(environment, property_file, property):
        environment_dir = os.path.join(settings.environments_path, environment)
        properties = load_properties_file(os.path.join(environment_dir, property_file))
        return property in properties

    indexable_components = filter(lambda x: property_file_has_property(args.environment, x, "SEARCH_CLUSTER_NAME"), available_components)
    components = [m.group(2) for m in [available_components_pattern.match(elem) for elem in indexable_components]]

    return " ".join(components)


def main(main_args):
    args = autocomplete(args=main_args[1:],
                        description="""Index all resources of a component for the given environment.""",
                        arg_acquisition_methods=[("environment", get_available_environments),
                                                 ("component", get_available_components)])

    # if this program call was for auto-completion purposes, exit program now.
    if args.complete:
        exit(0)

    index(args)

if __name__ == '__main__':
    main(sys.argv[1:])
