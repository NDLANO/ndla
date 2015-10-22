#!/usr/bin/env python
# coding:utf-8

import argparse
import os
import docker
import re
import git
import json
import fabric.api
import signal

from sys import platform
from bunch import bunchify
from ndla_utils import autocomplete

from termcolor import colored

class UndefinedEnvVarError(Exception):
    def __init__(self, var_name):
        self.value = var_name
    def __str__(self):
        return repr(self.var_name)

def abort_execution(signal, frame):
    fail_with_message("Execution terminated manually")

sigint_handler_function = abort_execution

class SigIntHandler():
    def __init__(self, handler_function):
        self.handler_function = handler_function
    def __enter__(self):
        global sigint_handler_function
        self.prev_sigint_handler = sigint_handler_function
        sigint_handler_function = self.handler_function
        signal.signal(signal.SIGINT, self.handler_function)
        return self.handler_function
    def __exit__(self, type, value, traceback):
        global sigint_handler_function
        sigint_handler_function = self.prev_sigint_handler
        signal.signal(signal.SIGINT, self.prev_sigint_handler)

def fail_with_message(message):
    print colored(">>> " + message, "red")
    exit(1)

def milestone_message(message):
    print colored(">>> " + message, "green")

def log_message(message):
    print ">>> " + message

def load_properties_file(filepath):
    params = bunchify({})
    regex_pattern = re.compile(r"^\s*([^=\s]+)\s*=\s*(.*)$")
    with open(filepath) as f:
        lines = f.readlines()
        for line in lines:
            match = regex_pattern.match(line)
            if match:
                # .properties file may contain environment variables, which needs to be resolved
                resolved_val = re.sub(r"\$([a-zA-Z0-9_]+)", lambda x: try_get_environment_variable(x.group(1)), match.group(2))
                params[match.group(1)] = resolved_val

    return params

def get_local_docker_connection():
    c = ""
    if platform.startswith("Linux"):
        c = docker.Client(base_url='unix://var/run/docker.sock')
    else:
        c = docker.Client(**docker.utils.kwargs_from_env())
    return c

def get_available_component_images(component):
    c = get_local_docker_connection()
    images = c.images()
    all_images = sum(map(lambda x: x[u'RepoTags'], images), [])
    pattern = re.compile("^ndla/%s:(.*)$" % component)
    relevant_images = filter(lambda x: pattern.match(x), all_images)
    return relevant_images

def stop_local_component_containers(environment, component, properties):
    c = get_local_docker_connection()

    containers = filter(lambda x: x['Image'].startswith('ndla/%s' % component), c.containers())
    if(len(containers) == 0):
        milestone_message("No containers found for ndla/%s" % component)
        return
    container_ids = map(lambda x: x['Id'], containers)
    for id in container_ids:
        milestone_message("Stopping container %s for component %s" % (id, component))
        c.stop(id)

def stop_remote_component_containers(environment, component, properties):
    matching_components_pattern = re.compile("^([0-9a-f]+)\s+(ndla/%s.*)\s+.*$" % component)
    env_vars = get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    EC2_pk_path = os.path.join(env_vars.NDLA_DEPLOY, "environments", environment, "amazon", "NDLA.pem")
    EC2_container = properties.EC2_CONTAINER
    with fabric.api.settings(key_filename=EC2_pk_path, use_ssh_config=True, host_string=EC2_container), fabric.api.hide('output','running'):
        running_containers_str = fabric.api.run("docker ps")
        matching_containers = filter(matching_components_pattern.match, running_containers_str.splitlines())
        if len(matching_containers) == 0:
            return
        matching_ids = map(lambda x: matching_components_pattern.match(x).group(1), matching_containers)
        for container in matching_ids:
            milestone_message("Stopping container %s" % (container))
            fabric.api.run("docker stop %s" % container)

    return

def start_local_component_container(environment, component, tag, properties):
    c = get_local_docker_connection()
    env_vars = properties.copy()
    env_vars["HOST_ADDR"] = get_host_address(environment)
    available_images = sum(map(lambda x: x[u'RepoTags'], c.images()), [])
    image_id = "ndla/%s:%s" % (component, tag)
    log_volume = ""
    if "HOST_LOG_VOLUME" in properties and "DOCKER_LOG_VOLUME" in properties:
        log_volume = "%s:%s" % (properties.HOST_LOG_VOLUME, properties.DOCKER_LOG_VOLUME)
    if not image_id in available_images:
        pull_image_from_dockerhub(component, tag)
    container = c.create_container(
        image=image_id,
        environment=env_vars,
        volumes=[properties.HOST_LOG_VOLUME] if "HOST_LOG_VOLUME" in properties else [],
        detach=True,
        ports=[properties.APPLICATION_PORT],
        host_config=c.create_host_config(
            port_bindings={properties.APPLICATION_PORT: properties.HOST_BIND_PORT},
            restart_policy={"Name": "always"},
            binds=[log_volume] if log_volume != "" else []
            ))
    c.start(container.get('Id'))
    milestone_message("Started container %s for component %s" % (container.get('Id'), component))

def start_remote_component_container(environment, component, tag, properties):
    env_vars = get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    EC2_pk_path = os.path.join(env_vars.NDLA_DEPLOY, "environments", environment, "amazon", "NDLA.pem")
    log_volume = ""
    try:
        if properties.HOST_LOG_VOLUME != None and properties.DOCKER_LOG_VOLUME != None:
            log_volume = "-v %s:%s" % (properties.HOST_LOG_VOLUME, properties.DOCKER_LOG_VOLUME)
    except AttributeError as e:
        pass
    with fabric.api.settings(key_filename=EC2_pk_path, use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('output','running'):
        new_container = fabric.api.run("docker run -p %s:%s " % (properties.HOST_BIND_PORT, properties.APPLICATION_PORT)
                                        + "--env-file=%s.properties -d --restart=always -t " % (component)
                                        + "-e \"HOST_ADDR=%s\" %s ndla/%s:%s" % (get_host_address(environment), log_volume, component, tag))
        milestone_message("new container id: %s" % new_container)
        # delete environment file from remote host
        fabric.api.run("rm %s.properties" % component)

def get_host_address(environment):
    if platform.startswith("Linux"):
        return "127.0.0.1"

def push_image_to_dockerhub(component, tag):
    c = get_local_docker_connection()
    project_name = "ndla/%s" % component
    milestone_message("pushing %s:%s to dockerhub (press Ctrl-C to cancel)" % (project_name, tag))
    status = {'abort': False}
    def abort_function(signal, frame):
        status["abort"] = True
    with SigIntHandler(abort_function):
        for line in c.push(project_name, tag, stream=True):
            try:
                if status["abort"]:
                    print "Aborting pushing to DockerHub"
                    break
                report = json.loads(line)
                if report["status"] == "Image already exists":
                    print ">>> %s already exists" % report["id"]
                elif report["status"].startswith("Status:"):
                    print ">>> %s" % report["status"]
                else:
                    print ">>> %s" % (report["status"])
            except KeyError as e:
                pass

def pull_image_from_dockerhub(component, tag):
    c = get_local_docker_connection()
    print "image 'ndla/%s:%s' is not available. Pulling from DockerHub:" % (component, tag)
    for line in c.pull("ndla/%s" % component, tag=tag, stream=True):
        report = json.loads(line)
        if report["status"] == "Already exists":
            print ">>> %s already exists" % report["id"]
        elif report["status"].startswith("Status:"):
            print ">>> %s" % report["status"]

# Returns the same as $(git log --pretty=format:%h -n1)
def get_current_component_hash(component):
    env_vars = get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    repo = git.Repo(os.path.join(env_vars.NDLA_HOME, component))
    current_hash = repo.head.log()[-1].newhexsha
    return current_hash[0:7]

def has_uncommitted_changes(component):
    env_vars = get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    repo = git.Repo(os.path.join(env_vars.NDLA_HOME, component))
    diff = repo.index.diff(None)
    if len(diff) > 0:
        return True
    else:
        return False

def try_get_environment_variable(variable):
    result = os.environ.get(variable)
    if result == None:
        raise UndefinedEnvVarError(variable)
    return result

def upload_env_file_to_server(environment, component, properties):
    env_vars = get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    EC2_pk_path = os.path.join(env_vars.NDLA_DEPLOY, "environments", environment, "amazon", "NDLA.pem")
    properties_path = os.path.join(env_vars.NDLA_DEPLOY, "environments", environment, component + ".properties")
    with fabric.api.settings(key_filename=EC2_pk_path, use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('running'):
        milestone_message("Uploading %s to server %s" % (properties_path, properties.EC2_CONTAINER))
        fabric.api.put(properties_path, component + ".properties")
    return

def remove_env_file_from_server(environment, component, properties):
    env_vars = get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    EC2_pk_path = os.path.join(env_vars.NDLA_DEPLOY, "environments", environment, "amazon", "NDLA.pem")
    properties_path = os.path.join(env_vars.NDLA_DEPLOY, "environments", environment, component + ".properties")
    with fabric.api.settings(key_filename=EC2_pk_path, use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('running'):
        milestone_message("Removing %s from server %s" % (properties_path, properties.EC2_CONTAINER))
        fabric.api.run("rm %s.properties" % component)
    return

def deploy_to_local(environment, component, tag, properties):
    stop_local_component_containers(environment, component, properties)
    start_local_component_container(environment, component, tag, properties)
    return

def deploy_to_server(environment, component, tag, properties):
    env_vars = get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    push_image_to_dockerhub(component, tag)
    upload_env_file_to_server(environment, component, properties)
    stop_remote_component_containers(environment, component, properties)
    start_remote_component_container(environment, component, tag, properties)
    return

def deploy(environment, component, tag):
    env_vars = get_environment_variables(["NDLA_HOME", "NDLA_DEPLOY"])
    environment_dir = os.path.join(env_vars.NDLA_DEPLOY, "environments", environment)
    component_dir = os.path.join(env_vars.NDLA_HOME, component)

    # if tag to deploy has not been specified, find the current tag and use that for deployment
    if tag == None:
        build_properties = load_properties_file(os.path.join(component_dir, "build.properties"))
        version = build_properties.NDLAComponentVersion
        current_hash =  get_current_component_hash(component)
        new_tag = "v%s_%s" % (version, current_hash)
        deploy(environment, component, new_tag)
        return

    if has_uncommitted_changes(component):
        fail_with_message("Please commit all changes to %s before deploying." % component)
    properties = load_properties_file(os.path.join(environment_dir, component + ".properties"))
    milestone_message("Deploying component %s with tag %s to environment %s." % (component, tag, environment))

    if environment == "local":
        deploy_to_local(environment, component, tag, properties)
    else:
        deploy_to_server(environment, component, tag, properties)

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
    if not "environment" in args:
        exit(1)
    components_path = os.path.join(env_vars.NDLA_DEPLOY, "environments", args.environment)
    dir_contents = os.listdir(components_path)

    # find all files matching '*.properties' in specified environment folder, and return their prefixes
    # as component names.
    pattern = re.compile(r'(^([a-zA-Z1-9-]+).properties$)')
    components = [m.group(2) for m in [pattern.match(elem) for elem in dir_contents] if m]

    return " ".join(components)

def get_available_tags(args):
    pattern = re.compile("^ndla/%s:(.*)$" % args.component)
    if not "component" in args:
        exit(1)
    relevant_repo_tags = get_available_component_images(args.component)
    formatted_repo_tags = map(lambda x: pattern.match(x).group(1), relevant_repo_tags)
    return " ".join(formatted_repo_tags)

def main(main_args):
    try:
        args = autocomplete(main_args[1:], [("environment", get_available_environments),
                                            ("component", get_available_components),
                                            ("tag?", get_available_tags)])

        # if this program call was for auto-completion purposes, exit program now.
        if args.complete:
            exit(0)

        signal.signal(signal.SIGINT, sigint_handler_function)

        # create a dot-indexable dictionary object from args
        args = bunchify(args)
        deploy(args.environment, args.component, args.tag)
    except UndefinedEnvVarError as e:
        fail_with_message("Environment variable %s is not set. Exiting." % e.value)
    except git.InvalidGitRepositoryError as e:
        fail_with_message("path %s is not a git repository. Exiting." % e)
    except IOError as e:
        fail_with_message(str(e))

if __name__ == '__main__':
    main(sys.argv[1:])

