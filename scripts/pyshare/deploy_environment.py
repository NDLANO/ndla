#!/usr/bin/env python
# coding:utf-8
# TODO-KES: Data-volume-container

import os
import re
import fabric.api

import deploy_settings as settings

from bunch import bunchify
from ndla_utils import autocomplete2, get_available_environments, milestone_message, fail_with_message, api_run, get_host_address_for_deployment, get_component_in_current_dir
from fabric.context_managers import shell_env
from fabric.contrib.console import confirm
from deployment import Deployment


def main(main_args):
    try:
        args = autocomplete2(args=main_args[1:],
                            description="""Deploy a component to the specified environment. If no tag is specified,
                                           the latest tag for the specified component will be deployed.""",
                            arg_acquisition_methods=[("environment", get_available_environments),
                                                     ("component?", get_available_components),
                                                     ("tag?", lambda x:"")])

        # if this program call was for auto-completion purposes, exit program now.
        if args.complete:
            exit(0)

        settings.verify_environment_variables()

        args = bunchify(args)
        args.component = get_component_in_current_dir() if args.component is None else args.component

        deploy(Deployment(args.environment, args.component, args.tag))
    except IOError as e:
        fail_with_message(str(e))


def deploy(deployment):
    deployment.verify()
    milestone_message("Deploying {}:{} to {} ({})".format(deployment.component, deployment.tag, deployment.environment, deployment.server))
    if deployment.is_local_deploy():
        deploy_to_local(deployment)
    else:
        deploy_to_server(deployment)


def deploy_to_local(deployment):
    env_vars = {}

    if deployment.is_ndla_component():
        if deployment.is_snapshot_deploy():
            build_snapshot_component(deployment)
        env_vars["TAG"] = deployment.tag

    api_run(deployment, "docker-compose -f %s stop" % deployment.compose_file, env_vars)
    api_run(deployment, "docker-compose -f %s up -d" % deployment.compose_file, env_vars)


def deploy_to_server(deployment):
    if deployment.is_production_deploy():
        if not confirm("Do you really want to deploy {}:{} to {}?".format(deployment.component, deployment.tag, deployment.environment), default=False):
            milestone_message("Aborted deployment of {}:{} to {}".format(deployment.component, deployment.tag, deployment.environment))
            return

    if not image_exists(deployment):
        pull_image_from_dockerhub(deployment)

    upload_compose_file(deployment)
    api_run(deployment, "docker-compose -f %s stop" % deployment.compose_file_name)
    api_run(deployment, "docker-compose -f %s up -d" % deployment.compose_file_name,
            {"TAG": deployment.tag, "HOST_ADDR": get_host_address_for_deployment(deployment)})
    remove_compose_file(deployment)


def image_exists(deployment):
    count = api_run(deployment, "docker images {} | grep {} | wc -l".format(deployment.component, deployment.tag))
    return count == "1"


def pull_image_from_dockerhub(deployment):
    milestone_message("Pulling image '%s:%s' from DockerHub..." % (deployment.component, deployment.tag))
    api_run(deployment, "docker pull %s:%s" % (deployment.component, deployment.tag))


def upload_compose_file(deployment):
    with fabric.api.settings(use_ssh_config=True, host_string=deployment.server), fabric.api.hide('running'):
        milestone_message("Uploading %s to server %s" % (deployment.compose_file_name, deployment.server))
        fabric.api.put(deployment.compose_file, deployment.compose_file_name)


def remove_compose_file(deployment):
    milestone_message("Removing %s from server %s" % (deployment.compose_file_name, deployment.server))
    api_run(deployment, "rm %s" % deployment.compose_file_name)


def build_snapshot_component(deployment):
    with fabric.api.hide('running'), fabric.api.lcd(deployment.build_directory):
        fabric.api.local(deployment.build_command)


# TODO: Refactor to use the one in ndla_utils
def get_available_components(args):
    if settings.environments_path is None or "environment" not in args:
        exit(1)

    components_path = os.path.join(settings.environments_path, args.environment)

    components = []
    available_components_pattern = re.compile(r'(^([a-zA-Z0-9-]+).yml$)')
    for root, dir, files in os.walk(components_path):
        components.extend([os.path.join(root, m.group(2)).replace(components_path + '/', "") for m in [available_components_pattern.match(elem) for elem in files] if m])

    return " ".join(components)

if __name__ == '__main__':
    main(sys.argv[1:])
