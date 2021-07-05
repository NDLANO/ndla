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
import docker

from .s3 import S3
from base64 import b64decode
from .ndla_boto3 import AWSClient
from .ecr import ECR
from . import ndla_settings as settings
from .componentinfo import ComponentInfo, get_repoless_component
from .pacts.CanIDeploy import is_verified, is_pacticipant
from .pacts.PactBroker import PactBroker
from .helm import Helm, get_branch_of_component
from .ndla_utils import \
    get_all_chart_components, \
    get_all_local_components, \
    milestone_message, \
    warning_message, \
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


def get_helm_chart_version(env, component_name, version_str):
    versions = []
    for version_ent in Helm(env, verbose=False).list_releases(component_name):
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


def _validate_branch(component_info):
    branch = get_branch_of_component(component_info.component_name, component_info.tag)
    if branch != "master":
        warning_message(f"WARNING This release is not from master, but released from another branch ({branch}).")
        if not confirm("Are you sure you want to deploy?", default=False):
            fail_with_message("Canceled by user...")


def _deploy_to_server(component_info, skip_pact_verification, timeout, beta_mode):
    if not environment_is_correctly_set_up():
        error_message("Environment is not correctly set up. Cant deploy")
        return

    if component_info.component_name in settings.blacklisted_deployments.get(component_info.environment, []):
        error_message(
            "The following components are blacklisted in environment: '{}': [{}]".format(
                component_info.environment,
                ", ".join(settings.blacklisted_deployments.get(component_info.environment))))
        return

    _validate_branch(component_info)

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
                "Component {} is not a pacticipant, so pact verification is skipped! :)".format(
                    component_info.component_name))

    chart_version = get_helm_chart_version(
        component_info.environment,
        component_info.component_name,
        component_info.tag
    )

    repoless = get_repoless_component(component_info.component_name)
    if repoless and repoless.pre_deploy_function:
        info_message("Component has pre deploy function, executing...")
        repoless.pre_deploy_function(component_info.environment)

    helm = Helm(component_info.environment, verbose=False)

    values = {"beta": "true"} if beta_mode else None

    if helm.component_is_deployed(component_info.component_name):
        helm.upgrade(component_info, chart_version, values=values, timeout=timeout)
    else:
        helm.install(component_info, chart_version, values=values, timeout=timeout)

    if component_info.is_production_env():
        send_ndla_slack_message(component_info)

    PactBroker().update_environment_tag(component_info)


def _build_snapshot_component(component_info):
    with cd(component_info.build_directory):
        subprocess.call(component_info.build_command)

    tag_key = "%s_TAG" % component_info.component_name.upper().replace("-", "_")
    return {tag_key: component_info.tag}


def _pull_docker_image(image_name, tag):
    cli = docker.from_env(version="auto")
    image = "ndla/{}:{}".format(image_name, tag)
    repo_url = "{account_id}.dkr.ecr.eu-central-1.amazonaws.com/{image}".format(
        account_id=settings.aws_accounts["prod"], image=image)

    auth_token = ECR().get_login_token()
    username, password = b64decode(auth_token["authorizationToken"]).decode("utf-8").split(":")
    auth_config = {
        "username": username,
        "password": password,
        "registry": auth_token["proxyEndpoint"]
    }

    info_message("Pulling docker image '{}'".format(repo_url))
    info_message("This might take some time...")
    pulled_image = cli.images.pull(repo_url, auth_config=auth_config)

    pulled_image.tag(image)

    if pulled_image:
        milestone_message("Docker image '{}' pulled successfully...".format(repo_url))


def _fetch_and_load_component(component_info):
    if component_info.is_latest_tag():
        version = component_info.get_latest_release_key()
    else:
        version = component_info.tag

    _pull_docker_image(component_info.component_name, version)

    tag_key = "%s_TAG" % component_info.component_name.upper().replace("-", "_")
    return {tag_key: version}


def _fetch_and_load_all_components():
    component_tags = {}
    all_components = [component_name for component_name in get_all_local_components() if
                      component_name not in ["postgres"]]
    for component in all_components:
        tag_key, tag = list(_fetch_and_load_component(
            ComponentInfo(settings.local_environment, component, settings.latest_tag)).items())[0]
        component_tags[tag_key] = tag
    return component_tags


def _deploy_to_local(component_info):
    if component_info.is_full_deployment():
        env_vars = _fetch_and_load_all_components()
        run_local("docker-compose -f {} stop".format(component_info.all_compose_file), env_vars)
        if run_local("docker-compose -f {} up -d".format(component_info.all_compose_file), env_vars):
            milestone_message("Successfully deployed all components")
        return

    if component_info.is_ndla_component():
        if component_info.is_snapshot_tag():
            env_vars = _build_snapshot_component(component_info)
        else:
            env_vars = _fetch_and_load_component(component_info)
    else:
        env_vars = {}

    run_local(
        "docker-compose -f {} stop {}".format(
            component_info.all_compose_file,
            component_info.component_name
        ), env_vars
    )
    up_return_code = run_local(
        "docker-compose -f {} up -d --no-deps {}".format(
            component_info.all_compose_file,
            component_info.component_name
        ), env_vars
    )

    if up_return_code == 0:
        milestone_message("Successfully deployed {}".format(component_info))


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
    description = "Ny versjon av {release} med commit {commit} er lagt ut i {env} av {username}\n" \
        .format(release=component_info.component_name, commit=tag, env=component_info.environment,
                username=aws_username)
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


def deploy(component_info, skip_pact_verification=False, timeout="5m0s", beta_mode=False):
    component_info.verify_for_deployment()
    milestone_message(
        "Deploying {}:{} to {}".format(component_info.component_name, component_info.tag, component_info.environment))

    if component_info.is_local_env():
        _deploy_to_local(component_info)
    elif component_info.component_name == "migration-api":
        _deploy_migration_api(component_info)
    else:
        _deploy_to_server(component_info, skip_pact_verification, timeout, beta_mode)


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
        parser.add_argument("--timeout",
                            "-t",
                            help="Timeout before rollback if atomic upgrade not finished, defaults to: 5m0s",
                            default="5m0s")
        parser.add_argument("--beta", "-b",
                            help="Sets beta=true argument for deployments. Probably only works for editorial-frontend",
                            action="store_true")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print(' '.join(autocomplete(main_args[1:], {1: environments, 2: components})))
    else:

        check_deploy_branch()
        args = parse_args(main_args[1:])
        args.component = get_component_in_current_dir() if args.component is None else args.component
        deploy(ComponentInfo(args.environment, args.component, args.tag), not args.do_pact_verification,
               timeout=args.timeout, beta_mode=args.beta)


if __name__ == '__main__':
    main(sys.argv[1:])
