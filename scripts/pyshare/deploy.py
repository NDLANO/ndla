#!/usr/bin/env python
# coding:utf-8
import argparse
import fabric.api
import os
import re
from fabric.contrib.console import confirm
from zipfile import ZipFile

import ndla_settings as settings
from componentinfo import ComponentInfo
from ndla_boto3 import AWSClient
from ndla_utils import get_all_local_components, milestone_message, fail_with_message, get_component_in_current_dir, env_folders, autocomplete, \
    run_local, cd, check_deploy_branch, info_message
from s3 import S3


def _deploy_migration_api(component_info):
    user_at_host = "%s@%s" % (settings.migration_user, settings.migration_host)
    remote_release_path = "%s/%s" % (settings.migration_releases_directory, component_info.tag)

    with fabric.api.settings(use_ssh_config=False, host_string=user_at_host), fabric.api.hide('running', 'output'), fabric.api.cd(
            remote_release_path):
        release_id = fabric.api.run("basename $(pwd -P)")
        fabric.api.run("docker load -i %s" % ("image.tar.gz",))
        fabric.api.run("docker rm -f migration-api")
        fabric.api.run("TAG=%s docker-compose -f ./docker-compose.yml up -d" % release_id)

    milestone_message("Successfully deployed migration-api:%s" % release_id)


def _get_latest_tag_for_component(environment, component_name):
    objects = S3(settings.s3_bucket_codedeploy_name, environment).list_objects(component_name)
    if not objects or len(objects) < 1:
        fail_with_message("Failed to fetch information about component '%s'" % component_name)
        return None
    return objects[0]['Key']


def _deploy_to_server(component_info):
    component_name = component_info.component_name

    key = "{}/{}.zip".format(component_name, component_info.tag)
    if component_info.is_latest_tag():
        key = _get_latest_tag_for_component(component_info.environment, component_name)
    elif component_info.is_snapshot_tag():
        raise RuntimeError("Refusing to deploy %s" % component_info.tag)

    if component_info.is_production_env():
        if not confirm("Do you really want to deploy {}:{} to {}?".format(component_info.component_name, component_info.tag,
                                                                          component_info.environment), default=False):
            milestone_message("Aborted deployment of {}:{} to {}".format(component_info.component_name, component_info.tag,
                                                                         component_info.environment))
            return

    s3_object = S3(settings.s3_bucket_codedeploy_name, component_info.environment).get_object_meta(key)
    branch_name = s3_object.get("Metadata", {}).get("branch", "master") # Only new releases contains branch name. Assume all older releases are from master
    if branch_name != "master" and not confirm("Warning: This release is not from master ({}). Are you sure you know what you are doing?".format(branch_name), default=False):
        info_message("Aborting deployment..")
        return

    etag = s3_object["ETag"].replace("\"", "")
    revision = {
        "revisionType": "S3",
        "s3Location": {
            "bucket": settings.s3_bucket_codedeploy_name,
            "key": key,
            "bundleType": "zip",
            "eTag": etag
        }
    }

    aws_username = AWSClient().get_current_user().get("User", {}).get("UserName", "unknown")
    response = AWSClient().codedeploy.create_deployment(
        applicationName="%s.%s" % (component_info.environment, component_name),
        deploymentGroupName="{}.{}".format(component_info.environment, component_name),
        revision=revision,
        description=aws_username)

    if response['ResponseMetadata']['HTTPStatusCode'] != 200:
        milestone_message("Deployment failed!")
        return

    milestone_message("Deployment id: %s" % response['deploymentId'])


def _build_snapshot_component(component_info):
    with fabric.api.hide('running'), fabric.api.lcd(component_info.build_directory):
        fabric.api.local(component_info.build_command)

    tag_key = "%s_TAG" % component_info.component_name.upper().replace("-", "_")
    return {tag_key: component_info.tag}


def _fetch_released_component(key):
    destination_file_path = "/tmp/%s" % key
    destination_directory_path = os.path.dirname(destination_file_path)

    if not os.path.exists(destination_directory_path):
        os.makedirs(destination_directory_path)

    if not os.path.isfile(destination_file_path):
        milestone_message("Fetching release %s" % key)
        S3(settings.s3_bucket_codedeploy_name).download_file(key, destination_file_path)

    image_name = "image.tar.gz"
    with cd(destination_directory_path), ZipFile(destination_file_path) as zip:
        zip.extract(image_name)

    return os.path.join(destination_directory_path, image_name)


def _fetch_and_load_component(component_info):
    key = "{}/{}.zip".format(component_info.component_name, component_info.tag)
    if component_info.is_latest_tag():
        key = _get_latest_tag_for_component(component_info.environment, component_info.component_name)

    file_name = _fetch_released_component(key)
    run_local("docker load -i %s" % file_name)

    component_name, tag = re.search('^(.*)/(.*).zip$', key).groups()
    tag_key = "%s_TAG" % component_name.upper().replace("-", "_")
    return {tag_key: tag}


def _fetch_and_load_all_components():
    component_tags = {}
    all_components = filter(lambda component_name: component_name not in ["postgres", "search-engine"], get_all_local_components())
    for component in all_components:
        tag_key, tag = _fetch_and_load_component(ComponentInfo(settings.local_environment, component, settings.latest_tag)).items()[0]
        component_tags[tag_key] = tag
    return component_tags


def _deploy_to_local(component_info):
    if component_info.is_full_deployment():
        env_vars = _fetch_and_load_all_components()
        run_local("docker-compose -f {} stop".format(component_info.all_compose_file), env_vars)
        run_local("docker-compose -f {} up -d".format(component_info.all_compose_file), env_vars)
        return

    if component_info.is_ndla_component():
        if component_info.is_snapshot_tag():
            env_vars = _build_snapshot_component(component_info)
        else:
            env_vars = _fetch_and_load_component(component_info)
    else:
        env_vars = {}

    run_local("docker-compose -f {} stop {}".format(component_info.all_compose_file, component_info.component_name), env_vars)
    run_local("docker-compose -f {} up -d --no-deps {}".format(component_info.all_compose_file, component_info.component_name), env_vars)


def deploy(component_info):
    component_info.verify_for_deployment()
    milestone_message("Deploying {}:{} to {}".format(component_info.component_name, component_info.tag, component_info.environment))

    if component_info.is_local_env():
        _deploy_to_local(component_info)
    elif component_info.component_name == "migration-api":
        _deploy_migration_api(component_info)
    else:
        _deploy_to_server(component_info)


def main(main_args):
    components = get_all_local_components()
    environments = env_folders()

    def parse_args(args):
        prog = "ndla deploy"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Deploy a component to specified environment",
            epilog="""Example:
        $ {prog} <environment> <component> <tag> # Deploys component with specified tag to specified environment.
        $ {prog} <environment> <component> # Deploys the latest revision of the component to specified environment.
        $ {prog} <environment> # Deploys the latest revision of the component in current directory to specified environment.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('environment', help="Environment")
        parser.add_argument('component', nargs='?', help="Component to deploy. Pass 'all' to deploy all")
        parser.add_argument('tag', nargs='?', help="Revision of component to deploy")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print ' '.join(autocomplete(main_args[1:], {1: environments, 2: components}))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        args.component = get_component_in_current_dir() if args.component is None else args.component
        deploy(ComponentInfo(args.environment, args.component, args.tag))


if __name__ == '__main__':
    main(sys.argv[1:])
