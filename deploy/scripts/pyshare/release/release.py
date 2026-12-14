#!/usr/bin/env python3
# coding:utf-8
import argparse
import sys

import git
import os
import subprocess
from pathlib import Path

import docker
from docker.errors import ImageNotFound
from base64 import b64decode

from tabulate import tabulate

from ..release.release_summary import ReleaseSummary
from ..command import Command
from .. import ndla_settings as settings
from ..ndla_utils import (
    get_all_local_components,
    fail_with_message,
    milestone_message,
    cd,
    confirm,
    warning_message,
    info_message,
    environment_is_correctly_set_up,
    sanitize_docker_tag,
)
from ..componentinfo import (
    get_repoless_component,
    get_repoless_components,
    ComponentInfo,
    RepolessComponent,
)
from ..ecr import ECR
from ..docker_tags import (
    COMMIT_TAG_PATTERN,
    build_commit_branch_tag,
    extract_branch_from_tags,
)
from typing import Tuple, Any, cast

DEFAULT_PLATFORMS = ["linux/amd64", "linux/arm64"]


def running_on_ci() -> bool:
    ci_env = os.environ.get("CI", "false").lower().strip()
    return ci_env != "false"


def _ensure_ecr_login(ecr: ECR) -> None:
    auth_token = ecr.get_login_token()
    username, password = (
        b64decode(auth_token["authorizationToken"]).decode("utf-8").split(":")
    )
    registry = auth_token["proxyEndpoint"]
    subprocess.run(
        ["docker", "login", "-u", username, "--password-stdin", registry],
        input=password,
        text=True,
        check=True,
    )


def _parse_platforms(platforms_arg: str | None) -> list[str]:
    if not platforms_arg:
        return DEFAULT_PLATFORMS
    platforms = [p.strip() for p in platforms_arg.split(",") if p.strip()]

    return platforms or DEFAULT_PLATFORMS


def platform_tag(platform: str) -> str:
    return platform.replace("/", "-")


def _build_tags(
    release_tag: str, release_branch: str, platforms: list[str]
) -> list[str]:
    branch_tag = sanitize_docker_tag(release_branch)

    if len(platforms) == 1:
        info_message(
            "Partial multi arch build detected, only tagging with temporary architecture specific tags"
        )
        return _architecture_specific_tags(release_tag, platforms)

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
    return list(dict.fromkeys(tags))


def _buildx_env(repo_url: str, tags: list[str], platforms: list[str]) -> dict[str, str]:
    env = os.environ.copy()
    env["DOCKER_BUILD_CMD"] = "docker buildx build"
    if platforms == ["default"]:
        env["DOCKER_BUILD_ARGS"] = ""
    else:
        env["DOCKER_BUILD_ARGS"] = f"--platform {','.join(platforms)}"

    env["DOCKER_BUILD_ARGS"] += " --push"

    env["DOCKER_BUILD_TAG_ARGS"] = " ".join([f"--tag {repo_url}:{tag}" for tag in tags])
    return env


def _verify_clean_git_repo(component_dir: str) -> None:
    repo = git.Repo(component_dir, search_parent_directories=True)
    diff = repo.index.diff(None) + repo.index.diff("HEAD")
    if len(diff) > 0:
        raise RuntimeError(
            "{} has uncommitted changes. Aborting release.".format(component_dir)
        )


def _abort_if_release_exists(summary: ReleaseSummary, ecr: ECR) -> ReleaseSummary:
    component_name = summary.component_name
    release_name = summary.release_version
    try:
        existing_releases = [
            _primary_tag(image.get("imageTags", []))
            for image in _get_releases(component_name, ecr)
        ]
    except Exception:
        warning_message(
            f"Could not find existing releases for '{component_name}', if this is the first time the component is released this is expected."
        )
        existing_releases = []

    if release_name in existing_releases:
        img = f"{component_name}:{release_name}"
        summary.with_warning(f"A version of '{img}' already exists...")
        if running_on_ci():
            return summary.with_skipped()

        if confirm("Would you like to overwrite the remote release?", default=False):
            return summary
        else:
            return summary.with_skipped()
    return summary


def _build_release(
    component: ComponentInfo, summary: ReleaseSummary, ecr: ECR
) -> ReleaseSummary:
    component_name = component.component_name
    bake_file = component.bake_file

    if not bake_file and not os.path.isfile(
        os.path.join(component.build_directory, "build.sh")
    ):
        return summary.with_error(
            "Could not find file %s!"
            % (os.path.join(component.build_directory, "build.sh"))
        )

    summary = _abort_if_release_exists(summary, ecr)
    if not summary.success or summary.skipped:
        return summary

    _ensure_ecr_login(ecr)
    milestone_message("Building component {}".format(component_name))

    if bake_file:
        platforms = None if summary.platforms == ["default"] else summary.platforms
        subprocess.run(
            component.bake_command(
                tags=[f"{summary.repo_url}:{tag}" for tag in summary.tags],
                output="type=registry",
                platforms=platforms,
            ),
            cwd=settings.monorepo_root,
            env={
                **os.environ,
                **component.bake_variables(summary.release_version or "SNAPSHOT"),
            },
            check=True,
        )
        return summary

    build_env = _buildx_env(summary.repo_url, summary.tags, summary.platforms)

    with cd(component.build_directory):
        subprocess.run(
            component.build_command([summary.release_version or ""]),
            env=build_env,
            check=True,
        )

    return summary


def _build_in_repo_component(
    repoless_component: RepolessComponent,
    summary: ReleaseSummary,
    ecr: ECR,
) -> ReleaseSummary:
    if not repoless_component.should_build:
        # Should not build for components without dockerfile (Like plain parent helm charts)
        info_message(
            f"Component '{repoless_component.name}' has no specified dockerfile, skipping build step..."
        )
        return summary

    _ensure_ecr_login(ecr)

    dockerfile_path = os.path.join(
        repoless_component.dockerfile_path or "", "Dockerfile"
    )
    build_context = (
        repoless_component.build_context or repoless_component.dockerfile_path
    )

    cmd = [
        "docker",
        "buildx",
        "build",
        build_context or ".",
        "--file",
        dockerfile_path,
        "--platform",
        ",".join(DEFAULT_PLATFORMS),
        "--push",
    ]
    for tag in summary.tags:
        cmd.extend(["--tag", f"{summary.repo_url}:{tag}"])

    subprocess.run(cmd, check=True)
    return summary


def _image_exists_locally(image_name_with_tag_and_prefix: str) -> bool:
    cli = docker.from_env(version="auto")
    try:
        local_image = cli.images.get(image_name_with_tag_and_prefix)
        return image_name_with_tag_and_prefix in local_image.tags
    except ImageNotFound:
        return False


def _remote_image_exists(image_name_with_tag_and_prefix: str) -> bool:
    result = subprocess.run(
        ["docker", "manifest", "inspect", image_name_with_tag_and_prefix],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0


def _create_repository(repo_name: str, ecr: ECR) -> None:
    resp = ecr.create_repository(repo_name)
    info_message(
        "Created repository with name {}".format(resp["repositoryName"]), bold=True
    )


def create_repository_if_missing(component_with_prefix: str, ecr: ECR) -> None:
    repos = [repo["repositoryName"] for repo in ecr.get_repositories()]

    if component_with_prefix not in repos:
        if confirm(
            f"No repository with name {component_with_prefix} exists. Do you wish to create it?"
        ):
            _create_repository(component_with_prefix, ecr)


def _build_and_push_docker_image(
    component_info: ComponentInfo, summary: ReleaseSummary
) -> ReleaseSummary:
    component_name = component_info.component_name

    if summary.release_version is None or summary.release_branch is None:
        return summary.with_error("Release information missing version or branch")

    tags = _build_tags(
        summary.release_version, summary.release_branch, summary.platforms
    )
    summary.with_tags(tags)

    if component_name not in _get_all_releasable_components():
        return summary.with_error(
            "Component name {} is not releasable. "
            "Component has to be one of these: {}".format(
                component_name, _get_releasable_components()
            )
        )

    milestone_message("Releasing component {}".format(component_name))

    with ECR() as ecr:
        create_repository_if_missing(summary.image_name, ecr)
        repoless_component = get_repoless_component(component_name)

        if repoless_component:
            return _build_in_repo_component(repoless_component, summary, ecr)
        else:
            return _build_release(component_info, summary, ecr)


def _write_github_step_summary(result: ReleaseSummary) -> ReleaseSummary:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        info_message("No GITHUB_STEP_SUMMARY found, writing summary to stdout.")
        print(result.to_markdown())
        return result

    summary_file = Path(summary_path)

    try:
        with summary_file.open("a", encoding="utf-8") as handle:
            markdown = result.to_markdown()
            handle.write(markdown)
    except OSError as exc:
        warning_message(f"Could not write GitHub job summary: {exc}")

    if not result.success:
        sys.exit(1)

    return result


def __get_release_info(component_dir: str) -> Tuple[str, str]:
    """Gets release commit, and the branch we're releasing from. Also handles branch name if on ci."""
    repo = git.Repo(component_dir, search_parent_directories=True)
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


def _release(component_name: str, platforms: list[str]) -> ReleaseSummary:
    summary = ReleaseSummary(component_name, platforms)
    if not environment_is_correctly_set_up():
        return summary.with_error("Environment is not correctly set up. Cant release")

    component_info = ComponentInfo("test", component_name, None)

    _verify_clean_git_repo(component_info.build_directory)
    release_version, release_branch = __get_release_info(component_info.build_directory)
    summary.with_release_info(release_branch, release_version)

    summary = _build_and_push_docker_image(component_info, summary)

    if summary.success:
        milestone_message("Component released")
    else:
        warning_message("Component release failed")

    return summary


def _architecture_specific_tags(commit_tag: str, platforms: list[str]) -> list[str]:
    return [f"{commit_tag}-{platform_tag(platform)}" for platform in platforms]


def _create_manifest(
    component_name: str,
    platforms: list[str],
) -> ReleaseSummary:
    summary = ReleaseSummary(component_name, platforms)
    if not environment_is_correctly_set_up():
        return summary.with_error(
            "Environment is not correctly set up. Cant create manifest"
        )

    component_info = ComponentInfo("test", component_name, None)
    release_version, release_branch = __get_release_info(component_info.build_directory)
    summary.with_release_info(release_branch, release_version)

    resolved_platforms = platforms or DEFAULT_PLATFORMS
    if len(resolved_platforms) < 2:
        return summary.with_error(
            "Creating a multi-arch manifest requires at least two platforms."
        )

    tags_to_publish = _build_tags(release_version, release_branch, platforms)
    arch_tags = _architecture_specific_tags(release_version, resolved_platforms)
    summary.with_tags(tags_to_publish)

    with ECR() as ecr:
        _ensure_ecr_login(ecr)

    missing_platform_tags = [
        tag
        for tag in arch_tags
        if not _remote_image_exists(f"{summary.repo_url}:{tag}")
    ]
    if missing_platform_tags:
        return summary.with_error(
            "Missing platform specific images for manifest creation: {}".format(
                ", ".join(missing_platform_tags)
            )
        )

    milestone_message(
        "Creating multi-arch manifest(s) for {}".format(
            ", ".join([f"{summary.image_name}:{t}" for t in tags_to_publish])
        )
    )

    create_cmd = ["docker", "buildx", "imagetools", "create"]
    for tag in tags_to_publish:
        create_cmd.extend(["--tag", f"{summary.repo_url}:{tag}"])

    for platform_tag_name in arch_tags:
        create_cmd.append(f"{summary.repo_url}:{platform_tag_name}")

    subprocess.run(create_cmd, check=True)
    info_message(
        "Pushed manifest(s): {}".format(
            ", ".join([f"{summary.image_name}:{t}" for t in tags_to_publish])
        )
    )

    return summary


def _get_releases(component: str, ecr: ECR) -> list[dict[Any, Any]]:
    images = ecr.get_images("ndla/{}".format(component))
    images.sort(key=lambda x: x["imagePushedAt"], reverse=True)
    return images


def _get_repo_uri(component: str, ecr: ECR) -> str:
    component_with_prefix = "ndla/" + component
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


def _get_release_list(component: str, ecr: ECR) -> list[Any]:
    images = _get_releases(component, ecr)
    repo_uri = _get_repo_uri(component, ecr)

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
    with ECR() as ecr:
        releases = _get_releases(component, ecr)
    if not releases:
        fail_with_message(f"No releases found for component '{component}'")

    latest = releases[0]
    print(_primary_tag(latest.get("imageTags", [])))


def _list_releases(component: str) -> None:
    with ECR() as ecr:
        releases = _get_release_list(component, ecr)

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
        platforms = _parse_platforms(self.args.platforms)

        if self.args.create_manifest:
            summary = _create_manifest(self.args.component, platforms)
            _write_github_step_summary(summary)
            return None

        if self.args.latest_tag:
            return _latest_tag(self.args.component)

        if self.args.list:
            return _list_releases(self.args.component)

        summary = _release(self.args.component, platforms)
        _write_github_step_summary(summary)
        return None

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
        parser.add_argument(
            "--create-manifest",
            action="store_true",
            help="Create and push a multi-arch manifest from existing platform specific images.",
        )
        parser.add_argument(
            "--platforms",
            help="Comma-separated list of target platforms (default: linux/amd64,linux/arm64)",
        )

    @staticmethod
    def help() -> str:
        return "Releases a component"
