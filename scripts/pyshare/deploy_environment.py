#!/usr/bin/env python
# coding:utf-8

import fabric.api
import time
from bunch import bunchify
from fabric.contrib.console import confirm

import ndla_settings as settings
from componentinfo import ComponentInfo
from ndla_boto3 import AWSClient
from ndla_utils import autocomplete2, get_available_environments, get_components_for_environment, milestone_message, \
    fail_with_message, api_run, \
    get_component_in_current_dir


def s3_get_etag(bucket, key):
    return AWSClient().s3.head_object(Bucket=bucket, Key=key)['ETag']


def s3_list_objects(bucket, prefix=""):
    def s3_objects_sort_by_date(lst, newest_first=True):
        return sorted(lst['Contents'], key=lambda x: time.mktime(x['LastModified'].timetuple()), reverse=newest_first)

    return s3_objects_sort_by_date(AWSClient().s3.list_objects_v2(Bucket=bucket, Prefix=prefix))


def deploy_to_server(component_info):
    component_name = component_info.component.replace("ndla/", "")

    if component_info.is_production_env():
        if not confirm("Do you really want to deploy {}:{} to {}?".format(component_info.component, component_info.tag,
                                                                          component_info.environment), default=False):
            milestone_message("Aborted deployment of {}:{} to {}".format(component_info.component, component_info.tag,
                                                                         component_info.environment))
            return

    key = "{}/init-{}.zip".format(component_name, component_info.tag)
    # retrieve the latest release from S3 if tag is "latest"
    AWSClient().login(component_info.environment)
    if component_info.tag == settings.latest_tag:
        objects = s3_list_objects(settings.s3_bucket_codedeploy_name, component_name)
        key = objects[0]['Key']
    elif component_info.tag == settings.snapshot_tag:
        raise RuntimeError("Refusing to deploy %s" % component_info.tag)

    etag = s3_get_etag(settings.s3_bucket_codedeploy_name, key).replace("\"", "")
    revision = {
        "revisionType": "S3",
        "s3Location": {
            "bucket": settings.s3_bucket_codedeploy_name,
            "key": key,
            "bundleType": "zip",
            "eTag": etag
        }
    }
    response = AWSClient().codedeploy.create_deployment(
        applicationName="%s.%s" % (component_info.environment, component_name),
        deploymentGroupName="{}.{}".format(component_info.environment, component_name),
        revision=revision)

    if response['ResponseMetadata']['HTTPStatusCode'] != 200:
        milestone_message("Deployment failed!")
        return

    milestone_message("Deployment id: %s" % response['deploymentId'])


def deploy(component_info):
    component_info.verify_for_deployment()
    milestone_message(
        "Deploying {}:{} to {} ({})".format(component_info.component, component_info.tag, component_info.environment,
                                            component_info.userAtHost))

    if component_info.is_local_env():
        print "How to deploy to local?!"
    else:
        deploy_to_server(component_info)


def image_exists(component_info):
    count = api_run(component_info,
                    "docker images {} | grep {} | wc -l".format(component_info.component, component_info.tag))
    return count == "1"


def pull_image_from_dockerhub(component_info):
    milestone_message("Pulling image '%s:%s' from DockerHub..." % (component_info.component, component_info.tag))
    api_run(component_info, "docker pull %s:%s" % (component_info.component, component_info.tag))


def upload_compose_file(component_info):
    with fabric.api.settings(use_ssh_config=True, host_string=component_info.userAtHost), fabric.api.hide('running'):
        milestone_message(
            "Uploading %s to server %s" % (component_info.docker_compose_file_name, component_info.userAtHost))
        fabric.api.put(component_info.docker_compose_file, component_info.docker_compose_file_name)


def remove_compose_file(component_info):
    milestone_message(
        "Removing %s from server %s" % (component_info.docker_compose_file_name, component_info.userAtHost))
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
                                                      ("tag?", lambda x: "")])

        # if this program call was for auto-completion purposes, exit program now.
        if args.complete:
            exit(0)

        settings.verify_environment_variables()

        args = bunchify(args)
        args.component = get_component_in_current_dir() if args.component is None else args.component

        deploy(ComponentInfo(args.environment, args.component, args.tag))
    except IOError as e:
        fail_with_message(str(e))


if __name__ == '__main__':
    main(sys.argv[1:])
