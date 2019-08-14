#!/usr/bin/env python3
# coding:utf-8
import argparse
from typing import List

import git
import os
import re
import sys
import tempfile
import subprocess
import shlex
import shutil
import random
import string
import docker
from docker.errors import ImageNotFound
import yaml
import json
from tqdm import tqdm
from base64 import b64decode
from tabulate import tabulate
from zipfile import ZipFile

from . import ndla_settings as settings
from .ndla_boto3 import AWSClient
from .ndla_utils import get_all_local_components, fail_with_message, milestone_message, autocomplete, \
    check_deploy_branch, cd, confirm, warning_message, info_message, error_message, environment_is_correctly_set_up, \
    unified_diff
from .componentinfo import get_repoless_component, get_repoless_components
from .s3 import S3
from .ecr import ECR
from .ssh_utils import SFTPClient
from .helm import Helm


def _verify_clean_git_repo(component_dir):
    repo = git.Repo(component_dir)
    diff = repo.index.diff(None) + repo.index.diff('HEAD')
    if len(diff) > 0:
        raise RuntimeError("{} has uncommitted changes. Aborting release.".format(component_dir))


def _release_migration_api(release_dir, head_commit_id):
    oldcwd = os.getcwd()
    os.chdir(release_dir)

    with SFTPClient(settings.migration_host, settings.migration_user) as sftp:
        sftp.chdir(settings.migration_releases_directory)

        current_release_destination_dir = head_commit_id
        sftp.mkdir(current_release_destination_dir)
        sftp.chdir(current_release_destination_dir)

        milestone_message("Uploading...")
        sftp.put("./docker-compose.yml", "./docker-compose.yml")
        sftp.put("./image.tar.gz", "./image.tar.gz")

        sftp.chdir("..")
        sftp.remove("latest")
        sftp.symlink(current_release_destination_dir, "latest")

    os.chdir(oldcwd)


def _create_new_release_directory():
    tempdir = tempfile.gettempdir()
    target_dir = ''.join(random.choices(string.ascii_uppercase + string.digits, k=20))
    release_dir = os.path.join(tempdir, target_dir)

    shutil.copytree(settings.codedeploy_path, "{}/".format(release_dir))
    return release_dir


def old__prepare_release(component, component_dir, release_name):
    release_file_name = "{}/{}.zip".format(component, release_name)

    if S3(settings.s3_bucket_codedeploy_name).file_exists(release_file_name):
        fail_with_message(
            "A version with the same git hash has already been released. In order to avoid rollback-collisions every "
            "release has to have a unique name and thus only one release pr. git-hash")

    release_dir = _create_new_release_directory()
    return_code = 0
    with cd(component_dir):
        milestone_message("Building component {}".format(component))

        if not _image_exists_locally(f"ndla/{component}:{release_name}"):
            return_code += subprocess.call(
                shlex.split("./build.sh {}".format(release_name)))  # Commit id of HEAD as tag
        else:
            info_message("Image has already been built, skipping build step.")

        return_code += subprocess.call(
            shlex.split("docker save -o {}/image.tar ndla/{}:{}".format(release_dir, component, release_name)))
        return_code += subprocess.call(shlex.split("gzip -f {}/image.tar".format(release_dir)))

        with open("{}/deploy_environment.env".format(release_dir), "w") as f:
            f.write("TAG=%s\n" % release_name)
            f.write("COMPONENT_NAME=%s\n" % component)

        return_code += subprocess.call(shlex.split(
            "cp {}.yml {}/docker-compose.yml".format(os.path.join(settings.remote_docker_config_folder, component),
                                                     release_dir)))
        return_code += subprocess.call(shlex.split(
            "cp {}/standard-component.yml {}/standard-component.yml".format(settings.remote_docker_config_folder,
                                                                            release_dir)))

    if return_code != 0:
        subprocess.call(shlex.split("rm -rf {}".format(release_dir)))
        raise Exception("Failed to build release!")

    return release_dir


def old__upload_release_to_s3(release_dir, release_name, branch_name):
    tf = tempfile.TemporaryFile("w+b")

    with ZipFile(tf, "w", allowZip64=True) as zf, cd(release_dir):
        for dirname, subdirs, files in os.walk("./"):
            zf.write(dirname)
            for filename in files:
                zf.write(os.path.join(dirname, filename))

    tf.seek(0)

    with AWSClient("test") as client:
        client.s3.put_object(Bucket=settings.s3_bucket_codedeploy_name, Key=release_name, Body=tf,
                             Metadata={"branch": branch_name})


def _prepare_migration_api_release(component, component_dir, release_name):
    release_file_name = "{}/{}.zip".format(component, release_name)

    if S3(settings.s3_bucket_codedeploy_name).file_exists(release_file_name):
        fail_with_message(
            "A version with the same git hash has already been released. In order to avoid rollback-collisions every "
            "release has to have a unique name and thus only one release pr. git-hash")

    release_dir = _create_new_release_directory()
    return_code = 0
    with cd(component_dir):
        milestone_message("Building component {}".format(component))
        return_code += subprocess.call(shlex.split("./build.sh {}".format(release_name)))  # Commit id of HEAD as tag
        return_code += subprocess.call(
            shlex.split("docker save -o {}/image.tar ndla/{}:{}".format(release_dir, component, release_name)))
        return_code += subprocess.call(shlex.split("gzip -f {}/image.tar".format(release_dir)))

        with open("{}/deploy_environment.env".format(release_dir), "w") as f:
            f.write("TAG=%s\n" % release_name)
            f.write("COMPONENT_NAME=%s\n" % component)

        return_code += subprocess.call(shlex.split(
            "cp {}.yml {}/docker-compose.yml".format(os.path.join(settings.remote_docker_config_folder, component),
                                                     release_dir)))
        return_code += subprocess.call(shlex.split(
            "cp {}/standard-component.yml {}/standard-component.yml".format(settings.remote_docker_config_folder,
                                                                            release_dir)))

    if return_code != 0:
        subprocess.call(shlex.split("rm -rf {}".format(release_dir)))
        raise Exception("Failed to build release!")

    return release_dir


def _build_release(component, component_dir, release_name):
    if not os.path.isfile(os.path.join(component_dir, "build.sh")):
        fail_with_message("Could not find file %s!" % (os.path.join(component_dir, "build.sh")))

    try:
        existing_releases = [image.get("imageTags", [""])[0] for image in _get_releases(component)]
    except:
        warning_message(
            f"Could not find existing releases for '{component}', if this is the first time the component is released this is expected.")
        existing_releases = []

    if release_name in existing_releases:
        warning_message(f"A version of '{component}:{release_name}' already exists...")
        if not confirm("Would you like to skip build step and continue with the rest of the release process?",
                       default=False):
            fail_with_message("Aborting release...")
        else:
            return False

    if not _image_exists_locally(f"ndla/{component}:{release_name}"):
        with cd(component_dir):
            milestone_message("Building component {}".format(component))
            subprocess.call(shlex.split("./build.sh {}".format(release_name)))  # Commit id of HEAD as tag
    else:
        info_message("Image has already been built, skipping build step.")

    return True


def _build_in_repo_component(repoless_component, release_version):
    if not repoless_component.should_build:
        # Should not build for components without dockerfile (Like plain parent helm charts)
        info_message(f"Component '{repoless_component.name}' has no specified dockerfile, skipping build step...")
        return False

    docker_client = docker.from_env()
    docker_tag = f"ndla/{repoless_component.name}:{release_version}"

    dockerfile_path = os.path.join(repoless_component.dockerfile_path, "Dockerfile")
    build_context = repoless_component.build_context or repoless_component.dockerfile_path

    image, _ = docker_client.images.build(path=build_context, dockerfile=dockerfile_path, tag=docker_tag)
    return True


def _image_exists_locally(image_name_with_tag_and_prefix):
    cli = docker.from_env()
    try:
        local_image = cli.images.get(image_name_with_tag_and_prefix)
        return image_name_with_tag_and_prefix in local_image.tags
    except ImageNotFound:
        return False


def _push_image(image_name, tag, branch_name):
    cli = docker.from_env()
    image = "{}:{}".format(image_name, tag)
    repo_url = "{account_id}.dkr.ecr.eu-central-1.amazonaws.com/{image}".format(
        account_id=settings.aws_accounts["prod"], image=image)

    if not cli.images.get(image).tag(repo_url):
        warning_message("Failed to tag image!")

    auth_token = ECR().get_login_token()
    username, password = b64decode(auth_token["authorizationToken"]).decode("utf-8").split(":")
    auth_config = {
        "username": username,
        "password": password,
        "registry": auth_token["proxyEndpoint"]
    }

    print("pushing,", repo_url)

    progress_bars = {}
    previous_uploaded = {}

    for lines in cli.images.push(repo_url, auth_config=auth_config, stream=True):
        for line in lines.decode("utf-8").splitlines():
            x = json.loads(line)
            status = x.get('status')
            if status:
                uid = x.get('id')

                if uid and uid not in progress_bars:
                    progress_bars[uid] = tqdm(position=len(progress_bars))
                    progress_bars[uid].set_description(f"{status}: {uid}")

                if status == "Pushed":
                    tqdm.write(f"Id: '{uid}' uploaded sucessfully...")
                    progress_bars[uid].clear()
                    progress_bars[uid].close()
                    del progress_bars[uid]

                progress_detail = x.get('progressDetail', {})

                if progress_detail.get('total'):
                    progress_bars[uid].total = progress_detail.get('total')

                current = progress_detail.get('current')
                if current:
                    update_with = current - previous_uploaded.get(uid, 0)
                    previous_uploaded[current] = current
                    progress_bars[uid].update(update_with)


def _create_repository(repo_name):
    ecr = ECR()
    resp = ecr.create_repository(repo_name)
    info_message("Created repository with name {}".format(resp["repositoryName"]), bold=True)


def _build_and_push_docker_image(component, component_dir, release_name, release_branch):
    component_with_prefix = "ndla/{}".format(component)

    repoless_component = get_repoless_component(component)

    if component not in _get_releasable_components() + list(map(lambda c: c.name, get_repoless_components())):
        fail_with_message("Component name {} is not releasable. "
                          "Component has to be one of these: {}".format(component, _get_releasable_components()))

    milestone_message("Releasing component {}".format(component))

    if repoless_component:
        should_push = _build_in_repo_component(repoless_component, release_name)
    else:
        should_push = _build_release(component, component_dir, release_name)

    if should_push:
        repos = [repo["repositoryName"] for repo in ECR().get_repositories()]
        if component_with_prefix not in repos:
            if confirm("No repository with name {} exists. Do you wish to create it?".format(component_with_prefix)):
                _create_repository(component_with_prefix)

        _push_image(component_with_prefix, release_name, release_branch)

    return True


def _load_yaml_file(filename):
    with open(filename, "r") as f:
        yaml_content = yaml.load(f)
        f.seek(0)
        file_content = f.read().splitlines(keepends=True)
        return yaml_content, file_content


def _write_yaml_file(filename, content):
    with open(filename, "w+") as f:
        yaml.dump(content, f, default_flow_style=False)
        f.seek(0)
        return f.read().splitlines(keepends=True)


def _get_latest_chart_version(component_name):
    helm = Helm(settings.chart_repo_environment)
    helm.repo_update()
    releases = helm.list_releases(component_name)

    if len(releases) > 0:
        try:
            return list(map(int, releases[0]["chart_version"].split(".")))
        except ValueError:
            warning_message("Something weird happened when fetching latest chart version. Might not be a number")
    return None


def _prepare_and_push_helm_chart(component_name, release_version, update_chart):
    chart_dir = os.path.join(settings.charts_path, component_name)
    if not os.path.isdir(chart_dir):
        error_message(f"No chart with name {component_name} exists at {chart_dir}. No Helm chart will be released")
        return

    helm = Helm(settings.chart_repo_environment, verbose=True)

    latest_version: List[int] = _get_latest_chart_version(component_name) or [0, 0, 0]
    latest_version[-1] += 1

    with cd(chart_dir):
        chart_file = "Chart.yaml"
        info_message(f"Updating {chart_file}")

        chart_config, old_chart_contents = _load_yaml_file(chart_file)
        chart_config["appVersion"] = release_version
        chart_config["version"] = ".".join(map(str, latest_version))
        new_chart_contents = _write_yaml_file(chart_file, chart_config)

        if get_repoless_component(component_name):
            should_update_chart_image = get_repoless_component(component_name).should_build
        else:
            should_update_chart_image = True

        if should_update_chart_image:
            values_file = "values.yaml"
            info_message(f"Updating {values_file}")

            values_config, old_values_contents = _load_yaml_file(values_file)
            values_config["image"]["tag"] = release_version
            new_values_contents = _write_yaml_file(values_file, values_config)

            values_diff = unified_diff(old_values_contents, new_values_contents, values_file)
            sys.stdout.writelines(values_diff)

    chart_diff = unified_diff(old_chart_contents, new_chart_contents, chart_file)

    sys.stdout.writelines(chart_diff)

    if not update_chart:
        if not confirm(
                "\nThese are the changes made to the chart. Please update the file(s) manually if it is not correct, then press <Enter>. Does this look OK?",
                default=True):
            warning_message("Ok, the chart will not be released..")
            return

    helm.push(component_name)
    helm.repo_update()

    with cd(chart_dir):
        old_chart_yaml = yaml.load("\n".join(old_chart_contents))
        _write_yaml_file(chart_file, old_chart_yaml)

        if should_update_chart_image:
            old_values_yaml = yaml.load("\n".join(old_values_contents))
            _write_yaml_file(values_file, old_values_yaml)

    return True


def _release(env, component_name, update_chart):
    def new__release():
        if not environment_is_correctly_set_up(env):
            error_message("Environment is not correctly set up. Cant release")
            return

        component_dir = settings.ndla_deploy_path if get_repoless_component(component_name) else os.path.join(
            settings.ndla_home_path, component_name)

        _verify_clean_git_repo(component_dir)

        release_version, release_branch = __get_release_info(component_dir)

        if component_name == "migration-api":
            milestone_message("Releasing component {}".format(component_name))
            release_dir = _prepare_migration_api_release(component_name, component_dir, release_version)
            _release_migration_api(release_dir, release_version)
            return

        if not _build_and_push_docker_image(component_name, component_dir, release_version, release_branch):
            warning_message("Failed to release component. Aborting.")
            return

        if not _prepare_and_push_helm_chart(component_name, release_version, update_chart):
            return

        milestone_message("Component released")

    def old__release():
        os.environ['AWS_DEFAULT_REGION'] = 'eu-central-1'

        if not component_name in _get_releasable_components():
            fail_with_message(
                "Component name {} is not releasable. Component has to be one of these: {}".format(component_name,
                                                                                                   _get_releasable_components()))

        milestone_message("Releasing component {}".format(component_name))
        component_dir = os.path.join(settings.ndla_home_path, component_name)
        _verify_clean_git_repo(component_dir)

        if not os.path.isfile(os.path.join(component_dir, "build.sh")):
            fail_with_message("Could not find file %s!" % (os.path.join(component_dir, "build.sh")))

        release_name, release_branch = __get_release_info(component_dir)

        release_dir = old__prepare_release(component_name, component_dir, release_name)

        if component_name == "migration-api":
            _release_migration_api(release_dir, release_name)
        else:
            milestone_message("Uploading component to S3")
            s3_key = "{component}/{release_name}.zip".format(component=component_name, release_name=release_name)
            old__upload_release_to_s3(release_dir, s3_key, release_branch)
            subprocess.call(shlex.split("rm -rf {}".format(release_dir)))
        milestone_message("Component released")

    def __get_release_info(component_dir):
        """Gets release commit, and the branch we're releasing from. Also handles branch name if on travis."""
        repo = git.Repo(component_dir)
        full_release_hash = repo.head.commit.hexsha
        release_name = repo.git.rev_parse(full_release_hash, short=7)
        try:
            release_branch = repo.active_branch.name
        except TypeError:
            pr_postfix = "" if os.environ.get("TRAVIS_PULL_REQUEST", "false") == "false" else "-PR"
            travis_branch = os.environ.get("TRAVIS_BRANCH")
            if travis_branch:
                info_message("Detected CI build, using env 'TRAVIS_BRANCH' for branch name")
                release_branch = travis_branch + pr_postfix
            else:
                warning_message("Could not detect branch of release, this is not supposed to happen.")
                release_branch = "UNKNOWN"
        return release_name, release_branch

    if settings.env_is_k8s_enabled(env):
        return new__release()
    else:
        return old__release()


def _get_releases(component):
    ecr = ECR()
    images = ecr.get_images("ndla/{}".format(component))
    images.sort(key=lambda x: x["imagePushedAt"], reverse=True)
    return images


def _get_repo_uri(component):
    component_with_prefix = "ndla/" + component
    repo = filter(lambda repo: repo["repositoryName"] == component_with_prefix, ECR().get_repositories())
    return next(map(lambda x: x["repositoryUri"], repo))


def _list_releases(env, component):
    def new__list_releases(component):
        images = _get_releases(component)
        repo_uri = _get_repo_uri(component)
        releases = []

        for image in images:
            tag = image.get("imageTags", ["?"])[0]
            release_date = image["imagePushedAt"].strftime("%c")
            image_size_mib = image["imageSizeInBytes"] / 1024 / 1024
            repo = "{uri}:{tag}".format(uri=repo_uri, tag=tag)

            releases.append([tag, release_date, image_size_mib, repo])

        latest = releases[0][:]
        latest[0] = "latest"

        print(tabulate([latest] + releases, ["Name", "Release date", "Size (MiB)", "Repository"], tablefmt="plain"))

    def old__list_releases(component):
        component = component.replace("ndla/", "")
        objects = S3(settings.s3_bucket_codedeploy_name).list_objects(component)
        releases = []
        for object in objects:
            name_matches = re.search(r"^.*/(.*).zip$", object["Key"])
            if not name_matches:
                continue
            name = name_matches.group(1)
            release_date = object["LastModified"].strftime("%c")
            size_mib = "%.2f" % (object["Size"] / 1024. / 1024.)
            etag = object["ETag"]
            releases.append([name, release_date, size_mib, etag])

        latest = releases[0][:]
        latest[0] = "latest"
        print(tabulate([latest] + releases, ["Name", "Release date", "Size (MiB)", "ETag"], tablefmt="plain"))

    if settings.env_is_k8s_enabled(env):
        return new__list_releases(component)
    else:
        return old__list_releases(component)


def _get_releasable_components(env_name=""):
    def new__get_releasable_components():
        return [name for name in get_all_local_components() if not name in ['postgres', 'search-engine']]

    def old__get_releasable_components():
        return [name for name in get_all_local_components() if not name in ['postgres', 'search-engine']]

    if settings.env_is_k8s_enabled(env_name):
        return old__get_releasable_components()
    else:
        return new__get_releasable_components()


def main(main_args):
    components = _get_releasable_components() + list(map(lambda c: c.name, get_repoless_components()))

    def parse_args(args):
        prog = "ndla release"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Release a component",
            epilog="""Example:
        $ {prog} <component> # Release component and upload to artifact registry.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('environment',
                            help="Which environment to release to. Will be released to either the new kubernetes environment or the old one")
        parser.add_argument('component', help="Component to release")
        parser.add_argument('-l', '--list', action="store_true", help="List releases for a component")
        parser.add_argument('-u', '--update-chart', action="store_true",
                            help="Always answer yes to interactive update chart prompt. Useful for running from a script.")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print(' '.join(autocomplete(main_args[1:], {i: components for i in list(range(1, len(main_args)))})))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        if args.list:
            _list_releases(args.environment, args.component)
        else:
            _release(args.environment, args.component, args.update_chart)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
