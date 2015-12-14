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

import deploy_settings as settings

from sys import platform, stdout
from bunch import bunchify
from ndla_utils import autocomplete, load_properties_file, get_host_address

from termcolor import colored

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

def get_local_docker_connection():
    c = ""
    if platform.lower().startswith("linux"):
        c = docker.Client(base_url='unix://var/run/docker.sock')
    else:
        kwargs = docker.utils.kwargs_from_env()
        kwargs['tls'].assert_hostname = False
        c = docker.Client(**kwargs)
    return c

def get_available_component_images(component):
    c = get_local_docker_connection()
    images = c.images()
    all_images = sum(map(lambda x: x[u'RepoTags'], images), [])
    component_match_pattern = re.compile("^ndla/%s:(.*)$" % component)
    relevant_images = filter(lambda x: component_match_pattern.match(x), all_images)
    return relevant_images


def get_image_name(organization, component):
    image_name = component
    if organization != "":
        image_name = "%s/%s" % (organization, image_name)

    return image_name

def stop_local_component_containers(organization, component):
    c = get_local_docker_connection()
    image_to_stop = get_image_name(organization, component)

    containers = filter(lambda x: x['Image'].startswith(image_to_stop), c.containers())
    if(len(containers) == 0):
        milestone_message("No containers found for %s" % image_to_stop)
        return
    container_ids = map(lambda x: x['Id'], containers)
    for id in container_ids:
        milestone_message("Stopping container %s for component %s" % (id, image_to_stop))
        c.stop(id)

def stop_remote_component_containers(organization, component, properties):
    component_to_stop = get_image_name(organization, component)
    matching_components_pattern = re.compile("^([0-9a-f]+)\s+(%s.*)\s+.*$" % component_to_stop)
    with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('output','running'):
        running_containers_str = fabric.api.run("docker ps")
        matching_containers = filter(matching_components_pattern.match, running_containers_str.splitlines())
        if len(matching_containers) == 0:
            return
        matching_ids = map(lambda x: matching_components_pattern.match(x).group(1), matching_containers)
        for container in matching_ids:
            milestone_message("Stopping container %s" % (container))
            fabric.api.run("docker stop %s" % container)

    return

def start_local_component_container(environment, organization, component, tag, properties):
    c = get_local_docker_connection()
    env_vars = properties.copy()
    env_vars["HOST_ADDR"] = get_host_address(environment, properties)
    available_images = sum(map(lambda x: x[u'RepoTags'], c.images()), [])
    image_id = "%s:%s" % (get_image_name(organization, component), tag)
    log_volume = ""
    if "HOST_LOG_VOLUME" in properties and "DOCKER_LOG_VOLUME" in properties:
        log_volume = "%s:%s" % (properties.HOST_LOG_VOLUME, properties.DOCKER_LOG_VOLUME)
    container = c.create_container(
        image=image_id,
        environment=env_vars,
        volumes=[properties.HOST_LOG_VOLUME] if "HOST_LOG_VOLUME" in properties else [],
        detach=True,
        ports=[properties.APPLICATION_PORT],
        host_config=c.create_host_config(
            port_bindings={properties.APPLICATION_PORT: properties.HOST_BIND_PORT},
            restart_policy={"Name": "always"},
            binds=[log_volume] if log_volume != "" else [],
            volumes_from=properties.DATA_VOLUME_CONTAINER if "DATA_VOLUME_CONTAINER" in properties else []
            ))
    c.start(container.get('Id'))
    milestone_message("Started container %s for component %s" % (container.get('Id'), image_id))

def start_remote_component_container(environment, organization, component, tag, properties):
    volumes_from = "--volumes-from %s" % properties.DATA_VOLUME_CONTAINER if "DATA_VOLUME_CONTAINER" in properties else ""
    log_volume = ""
    image_to_start = get_image_name(organization, component)
    try:
        if properties.HOST_LOG_VOLUME != None and properties.DOCKER_LOG_VOLUME != None:
            log_volume = "-v %s:%s" % (properties.HOST_LOG_VOLUME, properties.DOCKER_LOG_VOLUME)
    except AttributeError as e:
        pass

    with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('output','running'):
        new_container = fabric.api.run("docker run -p %s:%s " % (properties.HOST_BIND_PORT, properties.APPLICATION_PORT)
                                        + "--env-file=%s.properties -d --restart=always -t %s " % (component, volumes_from)
                                        + "-e \"HOST_ADDR=%s\" %s %s:%s" % (get_host_address(environment, properties), log_volume, image_to_start, tag))
        milestone_message("new container id: %s" % new_container)


def push_image_to_dockerhub(organization, component, tag):
    c = get_local_docker_connection()
    project_name = get_image_name(organization, component)
    milestone_message("pushing %s:%s to dockerhub (press Ctrl-C to cancel)" % (project_name, tag))
    status = {'abort': False}
    def abort_function(signal, frame):
        status["abort"] = True
    with SigIntHandler(abort_function):
        last_image_id = ""
        for line in c.push(project_name, tag, stream=True):
            try:
                if status["abort"]:
                    print "Aborting pushing to DockerHub"
                    break
                report = json.loads(line)
                if last_image_id != "" and report["status"] != "Pushing":
                    # Force newline at end of image push progress
                    print ""
                    last_image_id = ""
                if report["status"] == "Image already exists":
                    print ">>> %s already exists" % report["id"]
                elif report["status"].startswith("Status:"):
                    print ">>> %s" % report["status"]
                elif report["status"] == "Pushing":
                    if last_image_id == report["id"]:
                        stdout.write("\r")
                    stdout.write(">>> Pushing %s. Progress: %s" % (report["id"], report["progress"]))
                    stdout.flush()
                    last_image_id = report["id"]
                elif report["status"] == "Image successfully pushed":
                    print ">>> Image %s successfully pushed." % report["id"]
                else:
                    print ">>> %s: %s" % (report["id"], report["status"])
            except KeyError as e:
                pass

def pull_image_from_dockerhub(environment, organization, component, tag, properties):
    image_name = get_image_name(organization, component)
    milestone_message("pulling image '%s:%s' from DockerHub..." % (image_name, tag))
    if environment == "local":
        c = get_local_docker_connection()
        for line in c.pull(image_name, tag=tag, stream=True):
            try:
                report = json.loads(line)
                if report["status"] == "Already exists":
                    print ">>> %s already exists" % report["id"]
                elif report["status"].startswith("Status:"):
                    print ">>> %s" % report["status"]
                else:
                    print ">>> %s" % report["status"]
            except KeyError:
                pass
    else:
        with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('running'):
            fabric.api.run("docker pull %s:%s" % (image_name, tag))

# Returns the same as $(git log --pretty=format:%h -n1)
def get_current_component_hash(component):
    repo = git.Repo(os.path.join(settings.ndla_home_path, component))
    current_hash = repo.head.log()[-1].newhexsha
    return current_hash[0:7]

def has_uncommitted_changes(component):
    repo = git.Repo(os.path.join(settings.ndla_home_path, component))
    diff = repo.index.diff(None)
    if len(diff) > 0:
        return True
    else:
        return False


def upload_env_file_to_server(environment, component, properties):
    properties_path = os.path.join(settings.ndla_deploy_path, "environments", environment, component + ".properties")
    with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('running'):
        milestone_message("Uploading %s to server %s" % (properties_path, properties.EC2_CONTAINER))
        fabric.api.put(properties_path, component + ".properties")
    return


def remove_env_file_from_server(environment, component, properties):
    properties_path = os.path.join(settings.ndla_deploy_path, "environments", environment, component + ".properties")
    with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('running'):
        milestone_message("Removing %s.properties from server %s" % (component, properties.EC2_CONTAINER))
        fabric.api.run("rm %s.properties" % component)
    return


def image_exists_locally(environment, organization, component, tag):
    image_name = get_image_name(organization, component)
    image_with_tag = "{}:{}".format(image_name, tag)
    if environment == "local":
        c = get_local_docker_connection()
        for image in c.images(name=image_name):
            for tag in image["RepoTags"]:
                if image_with_tag == tag:
                    milestone_message("%s exists locally. NOT pulling dockerhub" % (image_with_tag))
                    return True

    return False


def create_local_data_volume_container_if_missing(environment, component, tag, properties):
    c = get_local_docker_connection()
    env_vars = properties.copy()

    containers = filter(lambda x: '/' + properties.DATA_VOLUME_CONTAINER in x['Names'], c.containers(all=True))
    if len(containers) > 0:
        milestone_message("Using existing data volume container '%s' with container id '%s'." % (properties.DATA_VOLUME_CONTAINER, containers[0]["Id"]))
        return

    image_id = "ndla/%s:%s" % (component, tag)

    container = c.create_container(
            image=image_id,
            name=properties.DATA_VOLUME_CONTAINER,
            environment=env_vars,
            volumes=properties.VOLUME,
            detach=True,
            entrypoint="/bin/echo",
            command="Data container",
    )
    milestone_message("Created data volume container '%s' with container id '%s' for component '%s'" % (properties.DATA_VOLUME_CONTAINER, container.get('Id'), component))

def create_remote_data_volume_container_if_missing(environment, component, tag, properties):
    data_volume_container_pattern = re.compile("^([0-9a-f]+): (%s)$" % properties.DATA_VOLUME_CONTAINER)
    with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('output','running'):
        all_containers_str = fabric.api.run("docker ps --all --format \"{{.ID}}: {{.Names}}\"")
        matching_containers = filter(data_volume_container_pattern.match, all_containers_str.splitlines())
        if len(matching_containers) > 0:
            milestone_message("Using existing data volume container '%s'." % (matching_containers[0]))
            return


    with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('output','running'):
        new_container = fabric.api.run("docker create "
                                       + "--entrypoint=/bin/echo --env-file=%s.properties " % component
                                       + "--name=%s --volume=%s " % (properties.DATA_VOLUME_CONTAINER, properties.VOLUME)
                                       + "ndla/%s:%s Data container " % (component, tag))
        milestone_message("new container id: %s" % new_container)


def deploy_to_local(environment, organization, component, tag, properties):
    if not image_exists_locally(environment, organization, component, tag):
        pull_image_from_dockerhub(environment, organization, component, tag, properties)

    if "DATA_VOLUME_CONTAINER" in properties:
        create_local_data_volume_container_if_missing(environment, component, tag, properties)
    stop_local_component_containers(organization, component)
    start_local_component_container(environment, organization, component, tag, properties)
    return

def deploy_to_server(environment, organization, component, tag, properties):
    push_image_to_dockerhub(organization, component, tag)
    pull_image_from_dockerhub(environment, organization, component, tag, properties)
    upload_env_file_to_server(environment, component, properties)
    if "DATA_VOLUME_CONTAINER" in properties:
        create_remote_data_volume_container_if_missing(environment, component, tag, properties)
    stop_remote_component_containers(organization, component, properties)
    start_remote_component_container(environment, organization, component, tag, properties)
    remove_env_file_from_server(environment, component, properties)
    return

def deploy(environment, organization, component, tag):
    environment_dir = os.path.join(settings.environments_path, environment)
    component_dir = os.path.join(settings.ndla_home_path, component)

    build_properties = {}
    if os.path.isfile(os.path.join(component_dir, "build.properties")):
        build_properties = load_properties_file(os.path.join(component_dir, "build.properties"))
        organization = build_properties.NDLAOrganization

    if environment == "local" and tag == None and image_exists_locally(environment, organization, component, "snapshot"):
        deploy(environment, organization, component, "snapshot")
        return

    # if tag to deploy has not been specified, find the current tag and use that for deployment
    if tag == None:
        version = build_properties.NDLAComponentVersion
        current_hash =  get_current_component_hash(component)
        new_tag = "v%s_%s" % (version, current_hash)
        deploy(environment, organization, component, new_tag)
        return

    properties = load_properties_file(os.path.join(environment_dir, component + ".properties"))
    milestone_message("Deploying component %s with tag %s to environment %s." % (component, tag, environment))

    if environment == "local":
        deploy_to_local(environment, organization, component, tag, properties)
    else:
        if has_uncommitted_changes(component):
            fail_with_message("Please commit all changes to %s before deploying." % component)
        deploy_to_server(environment, organization, component, tag, properties)

def get_available_environments(args):
    if settings.environments_path == None:
        exit(1)
    return " ".join(os.listdir(settings.environments_path))

def get_available_components(args):
    if settings.environments_path == None or not "environment" in args:
        exit(1)
    components_path = os.path.join(settings.environments_path, args.environment)
    dir_contents = os.listdir(components_path)

    # find all files matching '*.properties' in specified environment folder, and return their prefixes
    # as component names.
    available_components_pattern = re.compile(r'(^([a-zA-Z0-9-]+).properties$)')
    components = [m.group(2) for m in [available_components_pattern.match(elem) for elem in dir_contents] if m]

    return " ".join(components)

def get_available_tags(args):
    if not "component" in args:
        exit(1)
    available_tags_pattern = re.compile("^ndla/%s:(.*)$" % args.component)
    relevant_repo_tags = get_available_component_images(args.component)
    formatted_repo_tags = map(lambda x: available_tags_pattern.match(x).group(1), relevant_repo_tags)
    return " ".join(formatted_repo_tags)

def main(main_args):
    try:
        args = autocomplete(args=main_args[1:],
                            description="""Deploy a component to the specified environment. If no tag is specified,
                                           the latest tag for the specified component will be deployed.""",
                            arg_acquisition_methods=[("environment", get_available_environments),
                                                     ("component", get_available_components),
                                                     ("tag?", get_available_tags)])

        # if this program call was for auto-completion purposes, exit program now.
        if args.complete:
            exit(0)

        signal.signal(signal.SIGINT, sigint_handler_function)

        if settings.ndla_home_path == None:
            fail_with_message("Environment variable $NDLA_HOME not set. Exiting.")
        if settings.ndla_deploy_path == None:
            fail_with_message("Environment variable $NDLA_DEPLOY not set. Exiting.")

        # create a dot-indexable dictionary object from args
        args = bunchify(args)
        deploy(args.environment, "", args.component, args.tag)
    except git.InvalidGitRepositoryError as e:
        fail_with_message("path %s is not a git repository. Exiting." % e)
    except IOError as e:
        fail_with_message(str(e))

if __name__ == '__main__':
    main(sys.argv[1:])

