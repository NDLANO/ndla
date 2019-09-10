#!/usr/bin/env python
# coding:utf-8
import os
import argparse
from fabric import Connection
from zipfile import ZipFile
import subprocess
import requests
import re
import sys
import tabulate
import json
import time

from .s3 import S3
from .ndla_boto3 import AWSClient
from . import ndla_settings as settings
from .componentinfo import ComponentInfo, get_repoless_component
from .pacts.CanIDeploy import is_verified, is_pacticipant
from .pacts.PactBroker import PactBroker
from .helm import Helm
from .ndla_utils import \
    get_all_local_components, \
    milestone_message, \
    fail_with_message, \
    get_component_in_current_dir, \
    env_folders, \
    autocomplete, \
    run_local, \
    cd, \
    check_deploy_branch, \
    info_message, \
    confirm, \
    environment_is_correctly_set_up, \
    error_message, \
    get_selection


def _deploy_migration_api(component_info):
    user_at_host = "%s@%s" % (settings.migration_user, settings.migration_host)
    remote_release_path = "%s/%s" % (settings.migration_releases_directory, component_info.tag)

    with Connection(user_at_host) as c:
        with c.cd(remote_release_path):
            release_id = c.run("basename $(pwd -P)").stdout.strip()
            c.run("docker load -i %s" % ("image.tar.gz",))
            c.run("docker rm -f migration-api")
            c.run("TAG=%s docker-compose -f ./docker-compose.yml up -d" % release_id)

    milestone_message("Successfully deployed migration-api:%s" % release_id)


def _deploy_to_server(component_info, skip_pact_verification):
    def old__deploy_to_server(component_info, skip_pact_verification):
        os.environ['AWS_DEFAULT_REGION'] = "eu-central-1"
        component_name = component_info.component_name

        key = "{}/{}.zip".format(component_name, component_info.tag)
        if component_info.is_latest_tag():
            key = component_info.get_latest_release_key()
            if not key:
                fail_with_message("Failed to fetch information about component '%s'" % component_name)
        elif component_info.is_snapshot_tag():
            raise RuntimeError("Refusing to deploy %s" % component_info.tag)

        if component_info.is_production_env():
            if not confirm(
                    "Do you really want to deploy {}:{} to {}?".format(component_info.component_name, component_info.tag,
                                                                       component_info.environment), default=False):
                milestone_message(
                    "Aborted deployment of {}:{} to {}".format(component_info.component_name, component_info.tag,
                                                               component_info.environment))
                return

        if component_info.is_production_env() and component_info.component_name in settings.ndla_slack_apps:
            send_ndla_slack_message(component_info)

        try:
            component_version = key.split('/')[-1].split('.')[0]
        except IndexError:
            component_version = component_info.tag

        if skip_pact_verification:
            pass
            # TODO: Uncomment this when most releases are tagging the pact-broker with their environment
            # if not confirm(colored("Skipping pact verification, are you 100% sure you know what you are doing?", "yellow")):
            #     milestone_message("Aborted deployment of {}:{} to {}".format(component_info.component_name,
            #                                                                  component_info.tag,
            #                                                                  component_info.environment))
            #     return
        else:
            if is_pacticipant(component_info.component_name):
                if not is_verified(component_info.environment, component_info.component_name, component_version):
                    fail_with_message("Deployment was not successfully verified at the broker.")
            else:
                info_message(
                    "Component {} is not a pacticipant, so pact verification is skipped! :)".format(component_name))

        s3_object = S3(settings.s3_bucket_codedeploy_name, component_info.environment).get_object_meta(key)
        # Only new releases contains branch name. Assume all older releases are from master
        branch_name = s3_object.get("Metadata", {}).get("branch", "master")
        if branch_name != "master" and not confirm(
                "Warning: This release is not from master ({}). Are you sure you know what you are doing?".format(
                    branch_name),
                default=False):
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

        aws_username = AWSClient.get_current_user().get("User", {}).get("UserName", "unknown")
        with AWSClient(component_info.environment) as client:
            response = client.codedeploy.create_deployment(
                applicationName="%s.%s" % (component_info.environment, component_name),
                deploymentGroupName="{}.{}".format(component_info.environment, component_name),
                revision=revision,
                description=aws_username)

            if response['ResponseMetadata']['HTTPStatusCode'] != 200:
                milestone_message("Deployment failed!")
                return

        milestone_message("Deployment id: %s" % response['deploymentId'])

    def get_helm_chart_version(env, component_name, version_str):
        versions = []
        for version_ent in Helm(env, verbose=True).list_releases(component_name):
            if version_str in [version_ent["chart_version"], version_ent["app_version"]]:
                versions.append(version_ent)

        if not versions:
            fail_with_message(f"Could not find any charts with version {version_str} for component {component_name}")

        if len(versions) > 1:
            headers = ["#"] + ["CHART VERSION", "APP VERSION", "DESCRIPTION"]
            rows = [[num] + [v["chart_version"], v["app_version"], v["description"]] for num, v in enumerate(versions)]
            print(tabulate.tabulate(rows, headers, tablefmt="plain"))
            selection = get_selection("Found several matching versions. Please select which one", 0, len(versions) - 1)
            return versions[selection]["chart_version"]

        return versions[0]["chart_version"]

    def new__deploy_to_server(component_info, skip_pact_verification):
        if not environment_is_correctly_set_up(component_info.environment):
            error_message("Environment is not correctly set up. Cant deploy")
            return

        component_version = component_info.tag

        if skip_pact_verification:
            pass
            # TODO: Uncomment this when most releases are tagging the pact-broker with their environment
            # if not confirm(colored("Skipping pact verification, are you 100% sure you know what you are doing?", "yellow")):
            #     milestone_message("Aborted deployment of {}:{} to {}".format(component_info.component_name,
            #                                                                  component_info.tag,
            #                                                                  component_info.environment))
            #     return
        else:
            if is_pacticipant(component_info.component_name):
                if not is_verified(component_info.environment, component_info.component_name, component_version):
                    fail_with_message("Deployment was not successfully verified at the broker.")
            else:
                info_message(
                    "Component {} is not a pacticipant, so pact verification is skipped! :)".format(component_info.component_name))

        chart_version = get_helm_chart_version(component_info.environment, component_info.component_name, component_info.tag)

        repoless = get_repoless_component(component_info.component_name)
        if repoless and repoless.pre_deploy_function:
            info_message("Component has pre deploy function, executing...")
            repoless.pre_deploy_function(component_info.environment)

        helm = Helm(component_info.environment, verbose=False)
        if helm.component_is_deployed(component_info.component_name):
            helm.upgrade(component_info, chart_version)
        else:
            helm.install(component_info, chart_version)

        if component_info.is_production_env() and component_info.component_name in settings.ndla_slack_apps:
            send_ndla_slack_message(component_info)

        PactBroker().update_environment_tag(component_info)

    if settings.env_is_k8s_enabled(component_info.environment):
        return new__deploy_to_server(component_info, skip_pact_verification)
    else:
        return old__deploy_to_server(component_info, skip_pact_verification)


def _build_snapshot_component(component_info):
    with cd(component_info.build_directory):
        subprocess.call(component_info.build_command)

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
        key = component_info.get_latest_release_key()

    file_name = _fetch_released_component(key)
    run_local("docker load -i %s" % file_name)

    component_name, tag = re.search('^(.*)/(.*).zip$', key).groups()
    tag_key = "%s_TAG" % component_name.upper().replace("-", "_")
    return {tag_key: tag}


def _fetch_and_load_all_components():
    component_tags = {}
    all_components = [component_name for component_name in get_all_local_components() if
                      component_name not in ["postgres", "search-engine"]]
    for component in all_components:
        tag_key, tag = list(_fetch_and_load_component(
            ComponentInfo(settings.local_environment, component, settings.latest_tag)).items())[0]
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

    run_local("docker-compose -f {} stop {}".format(component_info.all_compose_file, component_info.component_name),
              env_vars)
    run_local("docker-compose -f {} up -d --no-deps {}".format(component_info.all_compose_file,
                                                               component_info.component_name), env_vars)


def send_ndla_slack_message(component_info):
    def create_attachment(clr, timestamp, title, text, link):
        return {
            "title": title,
            "title_link": link,
            "color": clr,
            "ts": timestamp,
            "text": text
        }
    print("Sending slack message to NDLA")
    aws_username = AWSClient.get_current_user().get("User", {}).get("UserName", "unknown")
    tag = component_info.tag
    if tag == "latest":
        tag = component_info.get_latest_tag()
    github_url = f"https://github.com/NDLANO/{component_info.component_name}/tree/{tag}"
    description = "Ny versjon av {release} med commit {commit} legges ut i {env} av {username}\n" \
        .format(release=component_info.component_name, commit=tag, env=component_info.environment, username=aws_username)
    color = "#66e066"
    attachment = create_attachment(
        color,
        time.localtime(),
        component_info.component_name,
        description,
        github_url
    )

    payload_attachment = json.dumps([attachment])
    payload = {
        'token': settings.ndla_slack_token,
        'channel': 'deploy',
        'username': settings.ndla_slack_username,
        'attachments': payload_attachment
    }

    # Send message
    resp = requests.post("https://slack.com/api/chat.postMessage", data=payload)
    if resp.status_code != 200:
        raise Exception(
            "Failed to publish results to slack: response ({}) body was '{}'".format(resp.status_code, resp.text))


def deploy(component_info, skip_pact_verification=False):
    component_info.verify_for_deployment()
    milestone_message(
        "Deploying {}:{} to {}".format(component_info.component_name, component_info.tag, component_info.environment))

    if component_info.is_local_env():
        _deploy_to_local(component_info)
    elif component_info.component_name == "migration-api":
        _deploy_migration_api(component_info)
    else:
        _deploy_to_server(component_info, skip_pact_verification)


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
        # TODO: Replace --do-pact-verification with --skip-pact-verification when most releases are tagging the pact-broker with their environment
        # parser.add_argument("--skip-pact-verification", "-s",
        #                     action="store_true",
        #                     help="Skips verifying deployment at pact-broker.")
        parser.add_argument("--do-pact-verification", "-d", action="store_true",
                            help="Does pact verification with pact-broker.")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print(' '.join(autocomplete(main_args[1:], {1: environments, 2: components})))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        args.component = get_component_in_current_dir() if args.component is None else args.component
        deploy(ComponentInfo(args.environment, args.component, args.tag), not args.do_pact_verification)


if __name__ == '__main__':
    main(sys.argv[1:])
