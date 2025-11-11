#!/usr/bin/env python3
# coding:utf-8
import argparse

import git
import os
import subprocess
import docker
from docker.errors import ImageNotFound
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
    sanitize_docker_tag,
)
from .componentinfo import (
    get_repoless_component,
    get_repoless_components,
    ComponentInfo,
    RepolessComponent,
)
from .ecr import ECR
from .docker_tags import (
    COMMIT_TAG_PATTERN,
    build_commit_branch_tag,
    extract_branch_from_tags,
)
from typing import Tuple, Any, cast


def _verify_clean_git_repo(component_dir: str) -> None:
    repo = git.Repo(component_dir)
    diff = repo.index.diff(None) + repo.index.diff("HEAD")
    if len(diff) > 0:
        raise RuntimeError(
            "{} has uncommitted changes. Aborting release.".format(component_dir)
        )


def _build_release(component: ComponentInfo, release_name: str) -> bool:
    component_name = component.component_name

    if not os.path.isfile(os.path.join(component.build_directory, "build.sh")):
        fail_with_message(
            "Could not find file %s!"
            % (os.path.join(component.build_directory, "build.sh"))
        )

    try:
        existing_releases = [
            _primary_tag(image.get("imageTags", []))
            for image in _get_releases(component_name)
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


def _push_image(image_name: str, release_tag: str, release_branch: str) -> None:
    cli = docker.from_env(version="auto")
    local_reference = f"{image_name}:{release_tag}"

    try:
        image = cli.images.get(local_reference)
    except ImageNotFound:
        fail_with_message(
            f"Local image '{local_reference}' not found. Did the build step complete?"
        )
        return  # unreachable

    branch_tag = sanitize_docker_tag(release_branch)
    tags = [release_tag]

    if branch_tag and branch_tag not in tags:
        tags.append(branch_tag)

    commit_branch_tag = build_commit_branch_tag(release_tag, branch_tag)
    if commit_branch_tag and commit_branch_tag not in tags:
        tags.append(commit_branch_tag)

    latest_tag = settings.latest_tag
    if latest_tag and latest_tag not in tags:
        tags.append(latest_tag)

    # Preserve insertion order and avoid duplicates, even if branch equals latest
    tags = list(dict.fromkeys(tags))

    repo_url = "{account_id}.dkr.ecr.eu-central-1.amazonaws.com/{image}".format(
        account_id=settings.aws_accounts["prod"], image=image_name
    )

    info_message(
        f"Tagging image '{image_name}' with: {', '.join(tags)}",
    )

    for tag in tags:
        if not image.tag(repo_url, tag):
            warning_message(f"Failed to tag image '{repo_url}:{tag}'!")
        else:
            # Make the additional tags available locally as well for convenience
            image.tag(image_name, tag)

    with ECR() as ecr:
        auth_token = ecr.get_login_token()
    username, password = (
        b64decode(auth_token["authorizationToken"]).decode("utf-8").split(":")
    )
    auth_config = {
        "username": username,
        "password": password,
        "registry": auth_token["proxyEndpoint"],
    }

    for tag in tags:
        repo_with_tag = f"{repo_url}:{tag}"
        info_message(f"Pushing {repo_with_tag}")

        progress_bars: dict[str, tqdm[Any]] = {}
        previous_uploaded: dict[str, int] = {}

        for lines in cli.images.push(
            repo_with_tag, auth_config=auth_config, stream=True
        ):
            for line in lines.decode("utf-8").splitlines():
                if not line:
                    continue
                x = json.loads(line)
                status: str | None = x.get("status")
                if not status:
                    continue

                uid: str | None = x.get("id")
                if not uid:
                    continue

                if uid not in progress_bars:
                    progress_bars[uid] = tqdm(position=len(progress_bars))
                    progress_bars[uid].set_description(f"{status}: {uid}")

                if status == "Pushed":
                    tqdm.write(f"Id: '{uid}' uploaded successfully...")
                    progress_bars[uid].clear()
                    progress_bars[uid].close()
                    del progress_bars[uid]
                    continue

                progress_detail: dict[Any, Any] = x.get("progressDetail", {})

                total = progress_detail.get("total")
                if total:
                    progress_bars[uid].total = total

                current = progress_detail.get("current")
                if current is not None:
                    previous = previous_uploaded.get(uid, 0)
                    progress_bars[uid].update(current - previous)
                    previous_uploaded[uid] = current


def _create_repository(repo_name: str) -> None:
    with ECR() as ecr:
        resp = ecr.create_repository(repo_name)
        info_message(
            "Created repository with name {}".format(resp["repositoryName"]), bold=True
        )


def _build_and_push_docker_image(
    component_info: ComponentInfo, release_name: str, release_branch: str
) -> bool:
    component_name = component_info.component_name
    component_with_prefix = "ndla/{}".format(component_name)

    repoless_component = get_repoless_component(component_name)

    if component_name not in _get_all_releasable_components():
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
        with ECR() as ecr:
            repos = [repo["repositoryName"] for repo in ecr.get_repositories()]
        if component_with_prefix not in repos:
            if confirm(
                "No repository with name {} exists. Do you wish to create it?".format(
                    component_with_prefix
                )
            ):
                _create_repository(component_with_prefix)

        _push_image(component_with_prefix, release_name, release_branch)

    return True


def __get_release_info(component_dir: str) -> Tuple[str, str]:
    """Gets release commit, and the branch we're releasing from. Also handles branch name if on ci."""
    repo = git.Repo(component_dir)
    full_release_hash = repo.head.commit.hexsha
    release_name = repo.git.rev_parse(full_release_hash, short=7)
    try:
        release_branch = repo.active_branch.name
    except TypeError:
        pr_postfix = (
            "" if os.environ.get("CI_PULL_REQUEST", "false") == "false" else "-PR"
        )
        ci_branch = os.environ.get("CI_BRANCH")
        if ci_branch:
            info_message("Detected CI build, using env 'CI_BRANCH' for branch name")
            release_branch = ci_branch + pr_postfix
        else:
            warning_message(
                "Could not detect branch of release, this is not supposed to happen."
            )
            release_branch = "UNKNOWN"
    return release_name, release_branch


def _release(component_name: str) -> None:
    if not environment_is_correctly_set_up():
        error_message("Environment is not correctly set up. Cant release")
        return

    component_info = ComponentInfo("test", component_name, None)

    _verify_clean_git_repo(component_info.build_directory)
    release_version, release_branch = __get_release_info(component_info.build_directory)

    if not _build_and_push_docker_image(
        component_info, release_version, release_branch
    ):
        warning_message("Failed to release component. Aborting.")
        return

    milestone_message("Component released")


def _get_releases(component: str) -> list[dict[Any, Any]]:
    with ECR() as ecr:
        images = ecr.get_images("ndla/{}".format(component))
        images.sort(key=lambda x: x["imagePushedAt"], reverse=True)
        return images


def _get_repo_uri(component: str) -> str:
    component_with_prefix = "ndla/" + component
    with ECR() as ecr:
        repo = filter(
            lambda repo: repo["repositoryName"] == component_with_prefix,
            ecr.get_repositories(),
        )
    return cast(str, next(map(lambda x: x["repositoryUri"], repo)))


def _primary_tag(tags: list[str]) -> str:
    if not tags:
        return "?"

    for tag in tags:
        if COMMIT_TAG_PATTERN.fullmatch(tag):
            return tag

    for tag in tags:
        if tag != settings.latest_tag:
            return tag

    return tags[0]


def _branch_tag(tags: list[str], primary_tag: str) -> str | None:
    commit_for_lookup = (
        primary_tag if COMMIT_TAG_PATTERN.fullmatch(primary_tag) else None
    )
    encoded_branch = extract_branch_from_tags(tags, commit_for_lookup)
    if encoded_branch:
        return encoded_branch

    for tag in tags:
        if tag in (primary_tag, settings.latest_tag):
            continue
        return tag
    return None


def _get_release_list(component: str) -> list[Any]:
    images = _get_releases(component)
    repo_uri = _get_repo_uri(component)

    releases = []

    for image in images:
        tags = image.get("imageTags", [])
        primary = _primary_tag(tags)
        branch = _branch_tag(tags, primary) or ""
        release_date = image["imagePushedAt"].strftime("%c")
        image_size_mib = image["imageSizeInBytes"] / 1024 / 1024
        repo = f"{repo_uri}:{primary}"

        releases.append(
            [
                primary,
                release_date,
                image_size_mib,
                repo,
                branch,
            ]
        )
    return releases


def _latest_tag(component: str) -> None:
    releases = _get_releases(component)
    if not releases:
        fail_with_message(f"No releases found for component '{component}'")

    latest = releases[0]
    print(_primary_tag(latest.get("imageTags", [])))


def _list_releases(component: str) -> None:
    releases = _get_release_list(component)

    if not releases:
        fail_with_message(f"No releases found for component '{component}'")

    latest = releases[0][:]
    latest[0] = settings.latest_tag

    print(
        tabulate(
            [latest] + releases,
            ["Name", "Release date", "Size (MiB)", "Repository", "Branch"],
            tablefmt="plain",
        )
    )


def _get_releasable_components() -> list[str]:
    return [name for name in get_all_local_components() if name not in ["postgres"]]


def _get_all_releasable_components() -> list[str]:
    return _get_releasable_components() + list(
        map(lambda c: c.name, get_repoless_components())
    )


class Release(Command):
    def start(self) -> None:
        if self.args.latest_tag:
            return _latest_tag(self.args.component)

        if self.args.list:
            return _list_releases(self.args.component)
        return _release(self.args.component)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Release a component"
        parser.epilog = """Example:
        $ {prog} <component> # Release component and upload to artifact registry.
        """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        component_arg = parser.add_argument("component", help="Component to release")
        component_arg.completer = lambda **kwargs: _get_all_releasable_components()  # type: ignore[attr-defined]
        parser.add_argument(
            "-l", "--list", action="store_true", help="List releases for a component"
        )
        parser.add_argument(
            "--latest-tag",
            action="store_true",
            help="Just show the latest tag of a component.",
        )

    @staticmethod
    def help() -> str:
        return "Releases a component"
