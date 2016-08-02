#!/usr/bin/env python
# coding:utf-8

import os
import fabric.api

import ndla_settings as settings
import boto3
import time

from bunch import bunchify
from ndla_utils import autocomplete2, get_available_environments, get_components_for_environment, milestone_message, fail_with_message, api_run, get_host_address, get_component_in_current_dir
from fabric.contrib.console import confirm
from componentinfo import ComponentInfo

def s3_get_etag(bucket, object):
    return boto3.client("s3").head_object(Bucket=bucket, Key=object)['ETag']


def s3_list_objects(bucket, prefix=""):
    def s3_objects_sort_by_date(lst, newest_first=True):
        return sorted(lst['Contents'], key=lambda x: time.mktime(x['LastModified'].timetuple()), reverse=newest_first)

    return s3_objects_sort_by_date(boto3.client("s3").list_objects_v2(Bucket=bucket, Prefix=prefix))

def new_deploy_to_server(component_info):
    component_name = component_info.component.replace("ndla/", "")

    if component_info.is_production_env():
        if not confirm("Do you really want to deploy {}:{} to {}?".format(component_info.component, component_info.tag, component_info.environment), default=False):
            milestone_message("Aborted deployment of {}:{} to {}".format(component_info.component, component_info.tag, component_info.environment))
            return

    key = "{}/init-{}.zip".format(component_name, component_info.tag)
    # retrieve the latest release from S3 if tag is "latest"
    if component_info.tag == settings.latest_tag:
        objects = s3_list_objects(settings.s3_bucket_codedeploy_name, component_name)
        key = objects[0]['Key']
    elif component_info.tag == settings.snapshot_tag:
        raise RuntimeError("Refusing to deploy %s" % component_info.tag)

    etag = s3_get_etag(settings.s3_bucket_codedeploy_name, key).replace("\"", "")
    codedeploy = boto3.client("codedeploy")
    revision = {
        "revisionType": "S3",
        "s3Location": {
            "bucket": settings.s3_bucket_codedeploy_name,
            "key": key,
            "bundleType": "zip",
            "eTag": etag
        }
    }
    response = codedeploy.create_deployment(applicationName=component_name, deploymentGroupName=component_name, revision=revision)

    if response['ResponseMetadata']['HTTPStatusCode'] != 200:
        milestone_message("Deployment failed!")
        return

    milestone_message("Deployment id: %s" % response['deploymentId'])

def new_deploy(component_info):
    component_info.verify_for_deployment()
    milestone_message("Deploying {}:{} to {} ({})".format(component_info.component, component_info.tag, component_info.environment, component_info.userAtHost))

    if component_info.is_local_env():
        print "How to deploy to local?!"
    else:
        new_deploy_to_server(component_info)

# def deploy(component_info):
#     component_info.verify_for_deployment()
#     milestone_message("Deploying {}:{} to {} ({})".format(component_info.component, component_info.tag, component_info.environment, component_info.userAtHost))
#     if component_info.is_local_env():
#         deploy_to_local(component_info)
#     else:
#         deploy_to_server(component_info)
#
# def deploy_to_local(component_info):
#     env_vars = {"TAG": component_info.tag}
#
#     if component_info.is_ndla_component():
#         if component_info.is_snapshot_tag():
#             build_snapshot_component(component_info)
#
#     if component_info.is_full_deployment():
#         api_run(component_info, "docker-compose -f {} stop".format(component_info.all_compose_file), env_vars)
#         api_run(component_info, "docker-compose -f {} up -d".format(component_info.all_compose_file), env_vars)
#     else:
#         api_run(component_info, "docker-compose -f {} stop {}".format(component_info.all_compose_file, component_info.componentWithoutGroup), env_vars)
#         api_run(component_info, "docker-compose -f {} up -d --no-deps {}".format(component_info.all_compose_file, component_info.componentWithoutGroup), env_vars)
#
#
#
# def deploy_to_server(component_info):
#     if component_info.is_production_env():
#         if not confirm("Do you really want to deploy {}:{} to {}?".format(component_info.component, component_info.tag, component_info.environment), default=False):
#             milestone_message("Aborted deployment of {}:{} to {}".format(component_info.component, component_info.tag, component_info.environment))
#             return
#
#     if component_info.is_latest_tag() or not image_exists(component_info):
#         pull_image_from_dockerhub(component_info)
#
#     upload_compose_file(component_info)
#
#     env_vars = {"TAG": component_info.tag, "HOST_ADDR": get_host_address(component_info)}
#
#     api_run(component_info, "docker-compose -f %s stop" % component_info.docker_compose_file_name, env_vars)
#     api_run(component_info, "docker-compose -f %s up -d" % component_info.docker_compose_file_name, env_vars)
#     remove_compose_file(component_info)


def image_exists(component_info):
    count = api_run(component_info, "docker images {} | grep {} | wc -l".format(component_info.component, component_info.tag))
    return count == "1"


def pull_image_from_dockerhub(component_info):
    milestone_message("Pulling image '%s:%s' from DockerHub..." % (component_info.component, component_info.tag))
    api_run(component_info, "docker pull %s:%s" % (component_info.component, component_info.tag))


def upload_compose_file(component_info):
    with fabric.api.settings(use_ssh_config=True, host_string=component_info.userAtHost), fabric.api.hide('running'):
        milestone_message("Uploading %s to server %s" % (component_info.docker_compose_file_name, component_info.userAtHost))
        fabric.api.put(component_info.docker_compose_file, component_info.docker_compose_file_name)


def remove_compose_file(component_info):
    milestone_message("Removing %s from server %s" % (component_info.docker_compose_file_name, component_info.userAtHost))
    api_run(component_info, "rm %s" % component_info.docker_compose_file_name)


def build_snapshot_component(component_info):
    with fabric.api.hide('running'), fabric.api.lcd(component_info.build_directory):
        fabric.api.local(component_info.build_command)


def get_available_components(args):
    if settings.environments_path is None or "environment" not in args:
        exit(1)

    return " ".join(get_components_for_environment(args.environment))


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

        # deploy(ComponentInfo(args.environment, args.component, args.tag))
        new_deploy(ComponentInfo(args.environment, args.component, args.tag))
    except IOError as e:
        fail_with_message(str(e))


if __name__ == '__main__':
    main(sys.argv[1:])
