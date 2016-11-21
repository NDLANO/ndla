#!/usr/bin/env python
# coding:utf-8
import argparse
from fabric.contrib.console import confirm
import fabric.api

import ndla_settings as settings
from componentinfo import ComponentInfo
from ndla_boto3 import AWSClient
from ndla_utils import get_components_for_environment, milestone_message, get_component_in_current_dir, env_folders, autocomplete
from s3 import S3

def _deploy_migration_api(component_info):
    user_at_host = "%s@%s" % (settings.migration_user, settings.migration_host)
    remote_release_path = "%s/%s" % (settings.migration_releases_directory, component_info.tag)

    with fabric.api.settings(use_ssh_config=False, host_string=user_at_host), \
         fabric.api.hide('running', 'output'), fabric.api.cd(remote_release_path):

        release_id = fabric.api.run("basename $(pwd -P)")
        fabric.api.run("docker load -i %s" % ("image.tar.gz",))
        fabric.api.run("docker rm -f migration-api")
        fabric.api.run("TAG=%s docker-compose -f ./docker-compose.yml up -d" % release_id)

        milestone_message("Successfully deployed migration-api:%s" % release_id)


def _deploy_to_server(component_info):
    component_name = component_info.component.replace("ndla/", "")

    if component_info.is_production_env():
        if not confirm("Do you really want to deploy {}:{} to {}?".format(component_info.component, component_info.tag,
                                                                          component_info.environment), default=False):
            milestone_message("Aborted deployment of {}:{} to {}".format(component_info.component, component_info.tag,
                                                                         component_info.environment))
            return

    key = "{}/{}.zip".format(component_name, component_info.tag)
    AWSClient().login(component_info.environment)
    if component_info.tag == settings.latest_tag:
        objects = S3(component_info.environment, settings.s3_bucket_codedeploy_name).list_objects(component_name)
        key = objects[0]['Key']
    elif component_info.tag == settings.snapshot_tag:
        raise RuntimeError("Refusing to deploy %s" % component_info.tag)

    etag = S3(component_info.environment, settings.s3_bucket_codedeploy_name).get_etag(key).replace("\"", "")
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
        "Deploying {}:{} to {}".format(component_info.component, component_info.tag, component_info.environment))

    if component_info.is_local_env():
        print "How to deploy to local?!"
    elif component_info.component_without_group == "migration-api":
        _deploy_migration_api(component_info)
    else:
        _deploy_to_server(component_info)


def _get_available_components(args):
    if settings.environments_path is None or "environment" not in args:
        exit(1)

    return " ".join(get_components_for_environment(args.environment))


def main(main_args):
    components = get_components_for_environment('test')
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
        parser.add_argument('component', nargs='?', help="Component to deploy")
        parser.add_argument('tag', nargs='?', help="Revision of component to deploy")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print ' '.join(autocomplete(main_args[1:], {1: environments, 2: components}))
    else:
        args = parse_args(main_args[1:])
        args.component = get_component_in_current_dir() if args.component is None else args.component
        deploy(ComponentInfo(args.environment, args.component, args.tag))


if __name__ == '__main__':
    main(sys.argv[1:])
