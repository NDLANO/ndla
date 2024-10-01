#!/usr/bin/env python3
# coding:utf-8
import argparse

import git
import os
import sys
import tempfile
import subprocess
import shutil
import random
import string
import docker
from docker.errors import ImageNotFound
from ruamel import yaml
from ruamel.yaml.scalarstring import SingleQuotedScalarString
import json
from tqdm import tqdm
from base64 import b64decode
from tabulate import tabulate


from .command import Command
from . import ndla_settings as settings
from .ndla_utils import (
    get_all_local_components,
    fail_with_message,
    milestone_message,
    cd,
    confirm,
    warning_message,
    info_message,
    error_message,
    environment_is_correctly_set_up,
    unified_diff,
)
from .componentinfo import (
    get_repoless_component,
    get_repoless_components,
    ComponentInfo,
    RepolessComponent,
)
from .ecr import ECR
from .helm import Helm
from .helm import get_all_charts_for_component, get_branch_from_chart
from typing import Tuple, Any, cast


def _verify_clean_git_repo(component_dir: str) -> None:
    repo = git.Repo(component_dir)  # type: ignore
    diff = repo.index.diff(None) + repo.index.diff("HEAD")
    if len(diff) > 0:
        raise RuntimeError(
            "{} has uncommitted changes. Aborting release.".format(component_dir)
        )


def _create_new_release_directory() -> str:
    tempdir = tempfile.gettempdir()
    target_dir = "".join(random.choices(string.ascii_uppercase + string.digits, k=20))
    release_dir = os.path.join(tempdir, target_dir)

    shutil.copytree(settings.codedeploy_path, "{}/".format(release_dir))
    return release_dir


def _build_release(component: ComponentInfo, release_name: str) -> bool:
    component_name = component.component_name

    if not os.path.isfile(os.path.join(component.build_directory, "build.sh")):
        fail_with_message(
            "Could not find file %s!"
            % (os.path.join(component.build_directory, "build.sh"))
        )

    try:
        existing_releases = [
            image.get("imageTags", [""])[0] for image in _get_releases(component_name)
        ]
    except Exception:
        warning_message(
            f"Could not find existing releases for '{component_name}', if this is the first time the component is released this is expected."
        )
        existing_releases = []

    if release_name in existing_releases:
        warning_message(
            f"A version of '{component_name}:{release_name}' already exists..."
        )
        if not confirm(
            "Would you like to skip build step and continue with the rest of the release process?",
            default=False,
        ):
            fail_with_message("Aborting release...")
        else:
            return False

    if not _image_exists_locally(f"ndla/{component_name}:{release_name}"):
        with cd(component.build_directory):
            milestone_message("Building component {}".format(component_name))
            subprocess.call(
                component.build_command([release_name])
            )  # Commit id of HEAD as tag
    else:
        info_message("Image has already been built, skipping build step.")

    return True


def _build_in_repo_component(
    repoless_component: RepolessComponent, release_version: str
) -> bool:
    if not repoless_component.should_build:
        # Should not build for components without dockerfile (Like plain parent helm charts)
        info_message(
            f"Component '{repoless_component.name}' has no specified dockerfile, skipping build step..."
        )
        return False

    docker_client = docker.from_env(version="auto")
    docker_tag = f"ndla/{repoless_component.name}:{release_version}"

    dockerfile_path = os.path.join(
        repoless_component.dockerfile_path or "", "Dockerfile"
    )
    build_context = (
        repoless_component.build_context or repoless_component.dockerfile_path
    )

    image, _ = docker_client.images.build(
        path=build_context, dockerfile=dockerfile_path, tag=docker_tag
    )
    return True


def _image_exists_locally(image_name_with_tag_and_prefix: str) -> bool:
    cli = docker.from_env(version="auto")
    try:
        local_image = cli.images.get(image_name_with_tag_and_prefix)
        return image_name_with_tag_and_prefix in local_image.tags
    except ImageNotFound:
        return False


def _push_image(image_name: str, tag: str) -> None:
    cli = docker.from_env(version="auto")
    image = "{}:{}".format(image_name, tag)
    repo_url = "{account_id}.dkr.ecr.eu-central-1.amazonaws.com/{image}".format(
        account_id=settings.aws_accounts["prod"], image=image
    )

    if not cli.images.get(image).tag(repo_url):
        warning_message("Failed to tag image!")

    auth_token = ECR().get_login_token()
    username, password = (
        b64decode(auth_token["authorizationToken"]).decode("utf-8").split(":")
    )
    auth_config = {
        "username": username,
        "password": password,
        "registry": auth_token["proxyEndpoint"],
    }

    print("pushing,", repo_url)

    progress_bars: dict[str, tqdm[Any]] = {}
    previous_uploaded: dict[str, int] = {}

    for lines in cli.images.push(repo_url, auth_config=auth_config, stream=True):
        for line in lines.decode("utf-8").splitlines():
            x = json.loads(line)
            status: str | None = x.get("status")
            if status:
                uid: str | None = x.get("id")

                if not uid:
                    continue

                if uid not in progress_bars:
                    progress_bars[uid] = tqdm(position=len(progress_bars))
                    progress_bars[uid].set_description(f"{status}: {uid}")

                if status == "Pushed":
                    tqdm.write(f"Id: '{uid}' uploaded sucessfully...")
                    progress_bars[uid].clear()
                    progress_bars[uid].close()
                    del progress_bars[uid]

                progress_detail: dict[Any, Any] = x.get("progressDetail", {})

                if progress_detail.get("total"):
                    progress_bars[uid].total = progress_detail.get("total")

                current = progress_detail.get("current")
                if current:
                    update_with = current - previous_uploaded.get(uid, 0)
                    previous_uploaded[current] = current
                    progress_bars[uid].update(update_with)


def _create_repository(repo_name: str) -> None:
    ecr = ECR()
    resp = ecr.create_repository(repo_name)
    info_message(
        "Created repository with name {}".format(resp["repositoryName"]), bold=True
    )


def _build_and_push_docker_image(
    component_info: ComponentInfo, release_name: str
) -> bool:
    component_name = component_info.component_name
    component_with_prefix = "ndla/{}".format(component_name)

    repoless_component = get_repoless_component(component_name)

    if component_name not in _get_releasable_components() + list(
        map(lambda c: c.name, get_repoless_components())
    ):
        fail_with_message(
            "Component name {} is not releasable. "
            "Component has to be one of these: {}".format(
                component_name, _get_releasable_components()
            )
        )

    milestone_message("Releasing component {}".format(component_name))

    if repoless_component:
        should_push = _build_in_repo_component(repoless_component, release_name)
    else:
        should_push = _build_release(component_info, release_name)

    if should_push:
        repos = [repo["repositoryName"] for repo in ECR().get_repositories()]
        if component_with_prefix not in repos:
            if confirm(
                "No repository with name {} exists. Do you wish to create it?".format(
                    component_with_prefix
                )
            ):
                _create_repository(component_with_prefix)

        _push_image(component_with_prefix, release_name)

    return True


def _load_yaml_file(filename: str) -> Tuple[dict[Any, Any], list[str]]:
    with open(filename, "r") as f:
        yaml_content = yaml.safe_load(f)
        f.seek(0)
        file_content = f.read().splitlines(keepends=True)
        return yaml_content, file_content


def _write_yaml_file(filename: str, content: dict[Any, Any]) -> list[str]:
    with open(filename, "w+") as f:
        yaml.round_trip_dump(content, f, default_flow_style=False)
        f.seek(0)
        return f.read().splitlines(keepends=True)


def _get_latest_chart_version(component_name: str) -> list[int] | None:
    helm = Helm(settings.chart_repo_environment)
    releases = helm.list_releases(component_name)

    if len(releases) > 0:
        try:
            return list(map(int, releases[0]["chart_version"].split(".")))
        except ValueError:
            warning_message(
                "Something weird happened when fetching latest chart version. Might not be a number"
            )
    return None


def _prepare_and_push_helm_chart(
    component_name: str, release_version: str, release_branch: str, update_chart: bool
) -> bool:
    chart_dir = os.path.join(settings.charts_path, component_name)
    if not os.path.isdir(chart_dir):
        error_message(
            f"No chart with name {component_name} exists at {chart_dir}. No Helm chart will be released"
        )
        return False

    helm = Helm(settings.chart_repo_environment, verbose=True)

    latest_version = _get_latest_chart_version(component_name) or [0, 0, 0]
    latest_version[-1] += 1

    with cd(chart_dir):
        chart_file = "Chart.yaml"
        info_message(f"Updating {chart_file}")

        chart_config, old_chart_contents = _load_yaml_file(chart_file)
        # This need to be quouted since some git hashes can actually be represented as scientific numbers and that is bad in this case.
        chart_config["appVersion"] = SingleQuotedScalarString(release_version)
        chart_config["version"] = SingleQuotedScalarString(
            ".".join(map(str, latest_version))
        )
        chart_config["keywords"] = chart_config.get("keywords", []) + [
            f"branch={release_branch}"
        ]

        new_chart_contents = _write_yaml_file(chart_file, chart_config)

        rl_component = get_repoless_component(component_name)
        if rl_component:
            should_update_chart_image = rl_component.should_build
        else:
            should_update_chart_image = True

        if should_update_chart_image:
            values_file = "values.yaml"
            info_message(f"Updating {values_file}")

            values_config, old_values_contents = _load_yaml_file(values_file)
            # This need to be quouted since some git hashes can actually be represented as scientific numbers and that is bad in this case.
            values_config["image"]["tag"] = SingleQuotedScalarString(release_version)
            new_values_contents = _write_yaml_file(values_file, values_config)

            values_diff = unified_diff(
                old_values_contents, new_values_contents, values_file
            )
            sys.stdout.writelines(values_diff)

    chart_diff = unified_diff(old_chart_contents, new_chart_contents, chart_file)

    sys.stdout.writelines(chart_diff)

    if not update_chart:
        if not confirm(
            "\nThese are the changes made to the chart. Please update the file(s) manually if it is not correct, then press <Enter>. Does this look OK?",
            default=True,
        ):
            warning_message("Ok, the chart will not be released..")
            return False

    helm.push(component_name)
    helm.repo_update()

    with cd(chart_dir):
        old_chart_yaml = yaml.safe_load("\n".join(old_chart_contents))
        _write_yaml_file(chart_file, old_chart_yaml)

        if should_update_chart_image:
            old_values_yaml = yaml.safe_load("\n".join(old_values_contents))
            _write_yaml_file(values_file, old_values_yaml)

    return True


def __get_release_info(component_dir: str) -> Tuple[str, str]:
    """Gets release commit, and the branch we're releasing from. Also handles branch name if on travis."""
    repo = git.Repo(component_dir)  # type: ignore
    full_release_hash = repo.head.commit.hexsha
    release_name = repo.git.rev_parse(full_release_hash, short=7)
    try:
        release_branch = repo.active_branch.name
    except TypeError:
        pr_postfix = (
            "" if os.environ.get("TRAVIS_PULL_REQUEST", "false") == "false" else "-PR"
        )
        travis_branch = os.environ.get("TRAVIS_BRANCH")
        if travis_branch:
            info_message("Detected CI build, using env 'TRAVIS_BRANCH' for branch name")
            release_branch = travis_branch + pr_postfix
        else:
            warning_message(
                "Could not detect branch of release, this is not supposed to happen."
            )
            release_branch = "UNKNOWN"
    return release_name, release_branch


def _release(component_name: str, update_chart: bool) -> None:
    if not environment_is_correctly_set_up():
        error_message("Environment is not correctly set up. Cant release")
        return

    component_info = ComponentInfo("test", component_name, None)

    _verify_clean_git_repo(component_info.build_directory)
    release_version, release_branch = __get_release_info(component_info.build_directory)

    if not _build_and_push_docker_image(component_info, release_version):
        warning_message("Failed to release component. Aborting.")
        return

    if component_info.is_helm_component():
        if not _prepare_and_push_helm_chart(
            component_name, release_version, release_branch, update_chart
        ):
            return

    milestone_message("Component released")


def _get_releases(component: str) -> list[dict[Any, Any]]:
    ecr = ECR()
    images = ecr.get_images("ndla/{}".format(component))
    images.sort(key=lambda x: x["imagePushedAt"], reverse=False)
    return images


def _get_repo_uri(component: str) -> str:
    component_with_prefix = "ndla/" + component
    repo = filter(
        lambda repo: repo["repositoryName"] == component_with_prefix,
        ECR().get_repositories(),
    )
    return cast(str, next(map(lambda x: x["repositoryUri"], repo)))


def _get_release_list(component: str) -> list[Any]:
    images = _get_releases(component)
    repo_uri = _get_repo_uri(component)
    charts = get_all_charts_for_component(component)

    releases = []

    for image in images:
        tag = image.get("imageTags", ["?"])[0]
        release_date = image["imagePushedAt"].strftime("%c")
        image_size_mib = image["imageSizeInBytes"] / 1024 / 1024
        repo = "{uri}:{tag}".format(uri=repo_uri, tag=tag)

        releases.append(
            [
                tag,
                release_date,
                image_size_mib,
                repo,
                get_branch_from_chart(charts.get(tag)),
            ]
        )
    return releases


def _latest_tag(component: str) -> None:
    releases = _get_releases(component)
    if not releases:
        fail_with_message(f"No releases found for component '{component}'")

    print(releases[-1]["imageTags"][0])


def _list_releases(component: str) -> None:
    releases = _get_release_list(component)

    latest = releases[0][:]
    latest[0] = "latest"

    print(
        tabulate(
            [latest] + releases,
            ["Name", "Release date", "Size (MiB)", "Repository", "Branch"],
            tablefmt="plain",
        )
    )


def _get_releasable_components() -> list[str]:
    return [name for name in get_all_local_components() if name not in ["postgres"]]


class Release(Command):
    def start(self) -> None:
        if self.args.latest_tag:
            return _latest_tag(self.args.component)

        if self.args.list:
            return _list_releases(self.args.component)
        return _release(self.args.component, self.args.update_chart)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Release a component"
        parser.epilog = """Example:
        $ {prog} <component> # Release component and upload to artifact registry.
        """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument("component", help="Component to release")
        parser.add_argument(
            "-l", "--list", action="store_true", help="List releases for a component"
        )
        parser.add_argument(
            "-u",
            "--update-chart",
            action="store_true",
            help="Always answer yes to interactive update chart prompt. Useful for running from a script.",
        )
        parser.add_argument(
            "--latest-tag",
            action="store_true",
            help="Just show the latest tag of a component.",
        )

    @staticmethod
    def help() -> str:
        return "Releases a component"
