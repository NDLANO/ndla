#!/usr/bin/env python3
# coding:utf-8
import argparse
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
from tabulate import tabulate
from zipfile import ZipFile

from . import ndla_settings as settings
from .ndla_boto3 import AWSClient
from .ndla_utils import get_all_local_components, fail_with_message, milestone_message, autocomplete, check_deploy_branch, cd
from .s3 import S3
from .ssh_utils import SFTPClient


def _verify_clean_git_repo(component_dir):
    repo = git.Repo(component_dir)
    diff = repo.index.diff(None) + repo.index.diff('HEAD')
    if len(diff) > 0:
        raise RuntimeError("{} has uncommited changes. Aborting release.".format(component_dir))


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

def _prepare_release(component, component_dir, release_name):
    release_file_name = "{}/{}.zip".format(component, release_name)

    if S3(settings.s3_bucket_codedeploy_name).file_exists(release_file_name):
        fail_with_message("A version with the same git hash has already been released. In order to avoid rollback-collisions every release has to have a unique name and thus only one release pr. git-hash")

    release_dir = _create_new_release_directory()
    return_code = 0
    with cd(component_dir):
        milestone_message("Building component {}".format(component))
        return_code += subprocess.call(shlex.split("./build.sh {}".format(release_name)))  # Commit id of HEAD as tag
        return_code += subprocess.call(shlex.split("docker save -o {}/image.tar ndla/{}:{}".format(release_dir, component, release_name)))
        return_code += subprocess.call(shlex.split("gzip -f {}/image.tar".format(release_dir)))

        with open("{}/deploy_environment.env".format(release_dir), "w") as f:
            f.write("TAG=%s\n" % release_name)
            f.write("COMPONENT_NAME=%s\n" % (component))

        return_code  += subprocess.call(shlex.split("cp {}.yml {}/docker-compose.yml".format(os.path.join(settings.remote_docker_config_folder, component), release_dir)))
        return_code += subprocess.call(shlex.split("cp {}/standard-component.yml {}/standard-component.yml".format(settings.remote_docker_config_folder, release_dir)))

    if return_code != 0:
        subprocess.call(shlex.split("rm -rf {}".format(release_dir)))
        raise Exception("Failed to build release!")

    return release_dir

def _upload_release_to_s3(release_dir, release_name, branch_name):
    tf = tempfile.TemporaryFile("w+b")

    with ZipFile(tf, "w", allowZip64=True) as zf, cd(release_dir):
        for dirname, subdirs, files in os.walk("./"):
            zf.write(dirname)
            for filename in files:
                zf.write(os.path.join(dirname, filename))

    tf.seek(0)

    AWSClient().login()
    AWSClient().s3.put_object(Bucket=settings.s3_bucket_codedeploy_name, Key=release_name, Body=tf, Metadata={"branch": branch_name})


def _release(component):
    if not component in _get_releasable_components():
        fail_with_message("Component name {} is not releasable. Component has to be one of these: {}".format(component, _get_releasable_components()))

    milestone_message("Releasing component {}".format(component))
    component_dir = os.path.join(settings.ndla_home_path, component)
    _verify_clean_git_repo(component_dir)

    if not os.path.isfile(os.path.join(component_dir, "build.sh")):
        fail_with_message("Could not find file %s!" % (os.path.join(component_dir, "build.sh")))

    release_name = git.Repo(component_dir).head.commit.hexsha[:7]
    release_branch = git.Repo(component_dir).active_branch.name
    release_dir = _prepare_release(component, component_dir, release_name)

    if component == "migration-api":
        _release_migration_api(release_dir, release_name)
    else:
        milestone_message("Uploading component to S3")
        s3_key = "{component}/{release_name}.zip".format(component=component, release_name=release_name)
        _upload_release_to_s3(release_dir, s3_key, release_branch)
        subprocess.call(shlex.split("rm -rf {}".format(release_dir)))
    milestone_message("Component released")


def _list_releases(component):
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


def _get_releasable_components():
    return [name for name in get_all_local_components() if not name in ['postgres', 'search-engine']]


def main(main_args):
    components = _get_releasable_components()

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
        parser.add_argument('component', help="Component to release")
        parser.add_argument('-l', '--list', action="store_true", help="List releases for a component")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print(' '.join(autocomplete(main_args[1:], {i: components for i in list(range(1, len(main_args)))})))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        if args.list:
            _list_releases(args.component)
        else:
            _release(args.component)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
