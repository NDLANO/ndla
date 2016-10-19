#!/usr/bin/env python
# coding:utf-8
import argparse
import time
from bunch import bunchify
from fabric.contrib.console import confirm

import ndla_settings as settings
from componentinfo import ComponentInfo
from ndla_boto3 import AWSClient
from ndla_utils import autocomplete2, get_available_environments, get_components_for_environment, milestone_message, \
    fail_with_message, get_component_in_current_dir, env_folders, autocomplete


def _s3_get_etag(bucket, key):
    return AWSClient().s3.head_object(Bucket=bucket, Key=key)['ETag']


def _s3_list_objects(bucket, prefix=""):
    def s3_objects_sort_by_date(lst, newest_first=True):
        return sorted(lst['Contents'], key=lambda x: time.mktime(x['LastModified'].timetuple()), reverse=newest_first)

    return s3_objects_sort_by_date(AWSClient().s3.list_objects_v2(Bucket=bucket, Prefix=prefix))


def _deploy_to_server(component_info):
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
        objects = _s3_list_objects(settings.s3_bucket_codedeploy_name, component_name)
        key = objects[0]['Key']
    elif component_info.tag == settings.snapshot_tag:
        raise RuntimeError("Refusing to deploy %s" % component_info.tag)

    etag = _s3_get_etag(settings.s3_bucket_codedeploy_name, key).replace("\"", "")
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
