#!/usr/bin/env python
# coding:utf-8

import argparse
import fabric
import os
import docker
import re
from bunch import bunchify
from autocomplete_arguments import autocomplete_arguments

from termcolor import colored

class UndefinedEnvVarError(Exception):
    def __init__(self, var_name):
        self.value = var_name
    def __str__(self):
        return repr(self.var_name)

def fail_with_message(message):
    print colored(">>> " + message, "red")
    exit(1)
    
def milestone_message(message):
    print colored(">>> " + message, "green")

def log_message(message):
    print ">>> " + message

def load_properties_file(filepath):
    params = {}
    regex_pattern = re.compile(r"^\s*([^=\s]+)\s*=\s*(.*)$")
    with open(filepath) as f:
        lines = f.readlines()
        for line in lines:
            match = regex_pattern.match(line)
            if match:
                params[match.group(1)] = match.group(2)

    return params

def get_available_component_images(args):
    env_vars = assert_and_get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    c = docker.Client(base_url='unix://var/run/docker.sock')
    images = c.images()
    all_images = sum(map(lambda x: x[u'RepoTags'], images), [])
    pattern = re.compile("^ndla/%s:(.*)$" % args.component)
    relevant_images = filter(lambda x: pattern.match(x), all_images)
    return relevant_images

def get_current_component_hash(component):
    return "defaced"

def has_uncommitted_changes(component):
    return False

def try_get_environment_variable(variable):
    result = os.environ.get(variable)
    if result == None:
        raise UndefinedEnvVarError(variable)
    return result

def deploy(args):
    env_vars = get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    environment_dir = os.path.join(env_vars.NDLA_DEPLOY, "environments", args.environment)
    component_dir = os.path.join(env_vars.NDLA_HOME, args.component)

    milestone_message("Deploying component %s to environment %s." % (args.component, args.environment))
    if has_uncommitted_changes(args.component):
        fail_with_message("Please commit all changes to %s before deploying." % args.component)
    properties = load_properties_file(os.path.join(environment_dir, args.component + ".properties"))

def get_environment_variables(variables):
    env_vars = bunchify({})
    for var_name in variables:
        var = try_get_environment_variable(var_name)
        env_vars[var_name] = var
    return env_vars

def assert_and_get_environment_variables(variables):
    try:
        env_vars = get_environment_variables(variables)
        return env_vars
    except UndefinedEnvVarError as e:
        exit(1)

def get_available_environments(args):
    env_vars = assert_and_get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    environments_path = os.path.join(env_vars.NDLA_DEPLOY, "environments")
    return " ".join(os.listdir(environments_path))

def get_available_components(args):
    env_vars = assert_and_get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    components_path = os.path.join(env_vars.NDLA_DEPLOY, "environments", args.environment)
    dir_contents = os.listdir(components_path)

    # find all files matching '*.properties' in specified environment folder, and return their prefixes
    # as component names.
    pattern = re.compile(r'(^([a-zA-Z1-9-]+).properties$)')
    components = [m.group(2) for m in [pattern.match(elem) for elem in dir_contents] if m]

    return " ".join(components)

def get_available_tags(args):
    pattern = re.compile("^ndla/%s:(.*)$" % args.component)
    relevant_repo_tags = get_available_component_images(args)
    formatted_repo_tags = map(lambda x: pattern.match(x).group(1), relevant_repo_tags)
    return " ".join(formatted_repo_tags)

def main(main_args):
    try:
        args = autocomplete_arguments(main_args[1:], [("environment", get_available_environments),
                                                      ("component", get_available_components),
                                                      ("tag", get_available_tags)])

        # if this program call was for auto-completion purposes, exit program now.
        if args.complete:
            exit(0)

        # create a dot-indexable dictionary object from args
        args = bunchify(args)
        deploy(args)
    except UndefinedEnvVarError as e:
        fail_with_message("Environment variable %s is not set. Exiting." % e.value)

if __name__ == '__main__':
    main(sys.argv[1:])

