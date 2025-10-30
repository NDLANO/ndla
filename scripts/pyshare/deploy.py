#!/usr/bin/env python
# coding:utf-8
import argparse
import os
from typing import Optional, List, Dict, TypedDict

import subprocess
import requests
import tabulate
import json
import time
import docker
from .Kong.GenerateConfig import GenerateConfig
from time import struct_time

from .command import Command
from base64 import b64decode
from .ndla_boto3 import AWSClient
from .ecr import ECR
from . import ndla_settings as settings
from .componentinfo import ComponentInfo
from .helm import Helm, get_branch_of_component
from .ndla_utils import (
    get_all_local_components,
    milestone_message,
    warning_message,
    fail_with_message,
    get_component_in_current_dir,
    run_local,
    cd,
    info_message,
    confirm,
    environment_is_correctly_set_up,
    error_message,
    get_selection,
    env_folders,
)


def get_helm_chart_version(
    env: str, component_name: str, version_str: str | None
) -> str:
    versions = []
    helm_releases = Helm(env, verbose=False).list_releases(component_name)
    if version_str == "SNAPSHOT":
        return helm_releases[0]["chart_version"]
    for version_ent in helm_releases:
        if version_str in [version_ent["chart_version"], version_ent["app_version"]]:
            versions.append(version_ent)

    if not versions:
        fail_with_message(
            f"Could not find any charts with version {version_str} for component {component_name}"
        )

    if len(versions) > 1:
        headers = ["#"] + ["CHART VERSION", "APP VERSION", "DESCRIPTION"]
        rows = [
            [num] + [v["chart_version"], v["app_version"], v["description"]]
            for num, v in enumerate(versions)
        ]
        print(tabulate.tabulate(rows, headers, tablefmt="plain"))
        selection = get_selection(
            "Found several matching versions. Please select which one",
            0,
            len(versions) - 1,
        )
        return versions[selection]["chart_version"]

    return versions[0]["chart_version"]


def preload_k3d_image(component_info: ComponentInfo) -> None:
    k3d_cluster_name = component_info.environment.removeprefix("k3d-")
    image_name = f"ndla/{component_info.component_name}:{component_info.tag}"
    info_message(
        f"Preloading image '{image_name}' into k3d cluster '{k3d_cluster_name}'"
    )

    subprocess.call(
        [
            "k3d",
            "image",
            "import",
            image_name,
            "--cluster",
            k3d_cluster_name,
        ]
    )


def _validate_branch(component_info: ComponentInfo) -> None:
    if component_info.is_local_env():
        return

    branch = get_branch_of_component(component_info.component_name, component_info.tag)
    if branch != "master":
        warning_message(
            f"WARNING This release is not from master, but released from another branch ({branch})."
        )
        if not confirm("Are you sure you want to deploy?", default=False):
            fail_with_message("Canceled by user...")


def _deploy_to_server(
    component_info: ComponentInfo, timeout: str, values: dict[str, str]
) -> None:
    if not environment_is_correctly_set_up():
        error_message("Environment is not correctly set up. Cant deploy")
        return

    if component_info.component_name in settings.blacklisted_deployments.get(
        component_info.environment, []
    ):
        error_message(
            "The following components are blacklisted in environment: '{}': [{}]".format(
                component_info.environment,
                ", ".join(
                    settings.blacklisted_deployments.get(component_info.environment, [])
                ),
            )
        )
        return

    _validate_branch(component_info)

    chart_version = get_helm_chart_version(
        component_info.environment, component_info.component_name, component_info.tag
    )

    helm = Helm(component_info.environment, verbose=False)

    helm_releases = helm.get_release(component_info.component_name)
    is_deployed = len(helm_releases) > 0

    if component_info.is_k3d_env():
        if component_info.is_ndla_component():
            if component_info.is_snapshot_tag():
                _build_snapshot_component(component_info)
            else:
                _fetch_and_load_component(component_info)
        preload_k3d_image(component_info)
        values["image.repository"] = "ndla/{}".format(component_info.component_name)
        values["image.tag"] = component_info.tag
        values["resources"] = "null"
        values["replicaCount"] = "1"
    print("Deploying chart version: {}".format(chart_version))

    if is_deployed:
        helm.upgrade(
            component_info,
            version=chart_version,
            releases=helm_releases,
            timeout=timeout,
            values=values,
        )
    else:
        helm.install(
            component_info, version=chart_version, timeout=timeout, values=values
        )

    if component_info.is_production_env():
        send_ndla_slack_message(component_info)


def _build_snapshot_component(component_info: ComponentInfo) -> dict[str, str]:
    with cd(component_info.build_directory):
        subprocess.call(component_info.build_command())

    tag_key = "%s_TAG" % component_info.component_name.upper().replace("-", "_")
    return {tag_key: component_info.tag}


def _pull_docker_image(image_name: str, tag: str) -> None:
    cli = docker.from_env(version="auto")
    image = "ndla/{}:{}".format(image_name, tag)
    repo_url = "{account_id}.dkr.ecr.eu-central-1.amazonaws.com/{image}".format(
        account_id=settings.aws_accounts["prod"], image=image
    )

    auth_token = ECR().get_login_token()
    username, password = (
        b64decode(auth_token["authorizationToken"]).decode("utf-8").split(":")
    )
    auth_config = {
        "username": username,
        "password": password,
        "registry": auth_token["proxyEndpoint"],
    }

    info_message("Pulling docker image '{}'".format(repo_url))
    info_message("This might take some time...")
    pulled_image = cli.images.pull(repo_url, auth_config=auth_config)

    pulled_image.tag(image)

    if pulled_image:
        milestone_message("Docker image '{}' pulled successfully...".format(repo_url))


def _fetch_and_load_component(component_info: ComponentInfo) -> dict[str, str]:
    if component_info.is_latest_tag():
        version = component_info.get_latest_release_key()
    else:
        version = component_info.tag

    _pull_docker_image(component_info.component_name, version)

    tag_key = "%s_TAG" % component_info.component_name.upper().replace("-", "_")
    return {tag_key: version}


def _fetch_and_load_all_components() -> dict[str, str]:
    component_tags = {}
    all_components = [
        component_name
        for component_name in get_all_local_components()
        if component_name not in settings.custom_components
    ]
    for component in all_components:
        tag_key, tag = list(
            _fetch_and_load_component(
                ComponentInfo(
                    settings.local_environment, component, settings.latest_tag
                )
            ).items()
        )[0]
        component_tags[tag_key] = tag
    return component_tags


def _deploy_to_local(component_info: ComponentInfo) -> None:
    if component_info.is_full_deployment():
        env_vars = _fetch_and_load_all_components()
        run_local(
            "docker compose -f {} stop".format(component_info.all_compose_file),
            env_vars,
        )
        if run_local(
            "docker compose -f {} up -d".format(component_info.all_compose_file),
            env_vars,
        ):
            milestone_message("Successfully deployed all components")
        return

    if component_info.is_ndla_component():
        if component_info.is_snapshot_tag():
            env_vars = _build_snapshot_component(component_info)
        else:
            env_vars = _fetch_and_load_component(component_info)
    else:
        env_vars = {}
    if component_info.component_name == "api-gateway" and not os.path.isfile(
        settings.kong_local_config_file
    ):
        args = type(
            "Args",
            (),
            {
                "env": component_info.environment,
                "auto_apply_local": False,
                "update_uuid_for_service": "",
                "apply_local": False,
            },
        )
        generator = GenerateConfig(args)  # type: ignore
        generator.start()
    run_local(
        "docker compose -f {} stop {}".format(
            component_info.all_compose_file, component_info.component_name
        ),
        env_vars,
    )
    up_return_code = run_local(
        "docker compose -f {} up -d --no-deps {}".format(
            component_info.all_compose_file, component_info.component_name
        ),
        env_vars,
    )

    if up_return_code == 0:
        milestone_message("Successfully deployed {}".format(component_info))


AttachmentDict = TypedDict(
    "AttachmentDict",
    {
        "title": str,
        "title_link": str,
        "color": str,
        "ts": struct_time,
        "text": str,
    },
)


def send_ndla_slack_message(component_info: ComponentInfo) -> None:
    def create_attachment(
        clr: str, timestamp: struct_time, title: str, text: str, link: str
    ) -> AttachmentDict:
        return {
            "title": title,
            "title_link": link,
            "color": clr,
            "ts": timestamp,
            "text": text,
        }

    print("Sending slack message to NDLA")
    aws_username = (
        AWSClient.get_current_user().get("User", {}).get("UserName", "unknown")
    )
    tag = component_info.tag
    if tag == "latest":
        tag = component_info.get_latest_tag()
    repo = (
        "backend"
        if component_info.is_backend_component()
        else component_info.component_name
    )
    github_url = f"https://github.com/NDLANO/{repo}/tree/{tag}"
    description = "Ny versjon av {release} med commit {commit} er lagt ut i {env} av {username}\n".format(
        release=component_info.component_name,
        commit=tag,
        env=component_info.environment,
        username=aws_username,
    )
    color = "#66e066"
    attachment = create_attachment(
        color, time.localtime(), component_info.component_name, description, github_url
    )

    payload_attachment = json.dumps([attachment])
    payload = {
        "token": settings.ndla_slack_token,
        "channel": "deploy",
        "username": settings.ndla_slack_username,
        "attachments": payload_attachment,
    }

    # Send message
    resp = requests.post("https://slack.com/api/chat.postMessage", data=payload)
    if resp.status_code != 200:
        raise Exception(
            "Failed to publish results to slack: response ({}) body was '{}'".format(
                resp.status_code, resp.text
            )
        )


def deploy(
    component_info: ComponentInfo,
    timeout: str = "5m0s",
    values: dict[str, str] | None = None,
) -> None:
    if values is None:
        values = {}

    component_info.verify_for_deployment()
    milestone_message(
        "Deploying {}:{} to {}".format(
            component_info.component_name,
            component_info.tag,
            component_info.environment,
        )
    )

    if component_info.is_docker_env():
        _deploy_to_local(component_info)
    else:
        _deploy_to_server(component_info, timeout, values)


def get_extra_env_values(extra_env: Optional[List[str]]) -> Dict[str, str]:
    if not extra_env:
        return {}

    d: Dict[str, str] = {}
    for idx, key_and_value in enumerate(extra_env):
        split = key_and_value.split("=")
        if len(split) != 2:
            warning_message(
                f"'{key_and_value}' format is incorrect, it should be '--extra-env KEY=VALUE'"
            )
            continue
        key, value = split
        d[f"extraEnvs[{idx}].name"] = key
        d[f"extraEnvs[{idx}].value"] = value

    return d


def get_values(sets: Optional[List[str]]) -> Dict[str, str]:
    if not sets:
        return {}

    d: Dict[str, str] = {}
    for key_and_value in sets:
        split = key_and_value.split("=")
        if len(split) != 2:
            warning_message(
                f"'{key_and_value}' format is incorrect, it should be '--set KEY=VALUE'"
            )
            continue
        key, value = split
        d[key] = value
    return d


def get_timeout(timeout: Optional[str], migration: Optional[bool]) -> str:
    if timeout:
        return timeout
    if migration:
        return "60m0s"
    return "5m0s"


class Deploy(Command):
    def start(self) -> None:
        self.args.component = (
            get_component_in_current_dir()
            if self.args.component is None
            else self.args.component
        )

        extra_env_values = get_extra_env_values(self.args.extra_env)
        migration_values = (
            {"disableLivenessProbe": "true"} if self.args.migration else {}
        )
        set_values = get_values(self.args.set)

        timeout = get_timeout(self.args.timeout, self.args.migration)

        component = ComponentInfo(
            self.args.environment, self.args.component, self.args.tag
        )
        values = {**extra_env_values, **migration_values, **set_values}
        deploy(component, timeout=timeout, values=values)

        if self.args.migration:
            milestone_message("Redeploying without migration variables...")
            deploy(component, timeout=timeout, values=extra_env_values)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Deploy a component to specified environment"
        parser.epilog = """Example:
        $ {prog} <environment> <component> <tag> # Deploys component with specified tag to specified environment.
        $ {prog} <environment> <component> # Deploys the latest revision from master of the component to specified environment.
        $ {prog} <environment> # Deploys the latest revision from master of the component in current directory to specified environment.
        """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawDescriptionHelpFormatter

        env_arg = parser.add_argument("environment", help="Environment")
        env_arg.completer = lambda **kwargs: env_folders(include_local=True)  # type: ignore[attr-defined]
        component_arg = parser.add_argument(
            "component", nargs="?", help="Component to deploy. Pass 'all' to deploy all"
        )
        component_arg.completer = lambda **kwargs: get_all_local_components() + ["all"]  # type: ignore[attr-defined]
        tag_arg = parser.add_argument(
            "tag",
            nargs="?",
            help="Revision of component to deploy, pass latest to deploy last master release.",
        )
        tag_arg.completer = lambda **kwargs: ["latest"]  # type: ignore[attr-defined]
        parser.add_argument(
            "--timeout",
            "-t",
            help="Timeout before rollback if atomic upgrade not finished, defaults to: 5m0s",
        )
        parser.add_argument(
            "--extra-env",
            "-e",
            help="Extra environment variable to add to deployment",
            action="append",
        )
        parser.add_argument(
            "--set",
            "-s",
            help="Extra sets to pass to the underlying helm chart",
            action="append",
        )
        parser.add_argument(
            "--migration",
            "-m",
            help="Pass migration environment variable to chart, this will disable liveness health checks and allow deployment to take a long time.",
            action="store_true",
        )

    @staticmethod
    def help() -> str:
        return "Deploy a component to the given environment"
