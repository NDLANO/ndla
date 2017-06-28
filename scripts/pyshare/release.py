#!/usr/bin/env python
# coding:utf-8
import argparse
import git
import os
import re
from fabric.api import local
from fabric.context_managers import lcd
from tabulate import tabulate

import ndla_settings as settings
from ndla_awscodedeploypush import Push
from ndla_utils import get_all_local_components, fail_with_message, milestone_message, autocomplete, check_deploy_branch
from s3 import S3
from ssh_utils import SFTPClient


def _verify_clean_git_repo(component_dir):
    repo = git.Repo(component_dir)
    diff = repo.index.diff(None) + repo.index.diff('HEAD')
    if len(diff) > 0:
        raise RuntimeError("{} has uncommited changes. Aborting release.".format(component_dir))


def _release_migration_api(codedeploy_path, head_commit_id):
    oldcwd = os.getcwd()
    os.chdir(codedeploy_path)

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


def _release(component):
    if not component in _get_releasable_components():
        fail_with_message("Component name {} is not releasable. Component has to be one of these: {}".format(component, _get_releasable_components()))
    milestone_message("Releasing component {}".format(component))
    component_name = component.replace("ndla/", "")
    component_dir = os.path.join(settings.ndla_home_path, component_name)
    codedeploy_path = os.path.join(settings.config_path, "codedeploy")
    _verify_clean_git_repo(component_dir)

    if not os.path.isfile(os.path.join(component_dir, "build.sh")):
        fail_with_message("Could not find file %s!" % (os.path.join(component_dir, "build.sh")))
    head_commit_id = git.Repo(component_dir).head.commit.hexsha[:7]
    release_file_name = "{}/{}.zip".format(component_name, head_commit_id)

    if S3(settings.s3_bucket_codedeploy_name).file_exists(release_file_name):
        fail_with_message("A version with the same git hash has already been released. In order to avoid rollback-collisions every release has to have a unique name and thus only one release pr. git-hash")

    with lcd(component_dir):
        milestone_message("Building component {}".format(component))
        local("./build.sh {}".format(head_commit_id))  # Commit id of HEAD as tag
        local("docker save -o {}/image.tar ndla/{}:{}".format(codedeploy_path, component, head_commit_id))
        local("gzip -f {}/image.tar".format(codedeploy_path))

        with open("{}/deploy_environment.env".format(codedeploy_path), "w") as f:
            f.write("TAG=%s\n" % head_commit_id)
            f.write("COMPONENT_NAME=%s\n" % (component_name))

        local("cp {}.yml {}/docker-compose.yml".format(os.path.join(settings.remote_docker_config_folder, component),
                                                       codedeploy_path))
        local("cp {}/standard-component.yml {}/standard-component.yml".format(settings.remote_docker_config_folder,
                                                                              codedeploy_path))

    if component == "migration-api":
        _release_migration_api(codedeploy_path, head_commit_id)
    else:
        with lcd(codedeploy_path):
            milestone_message("Uploading component to S3")
            Push().push("{}/.".format(codedeploy_path), settings.s3_bucket_codedeploy_name, release_file_name)
            local("rm image.tar.gz")
            local("rm docker-compose.yml")
            local("rm standard-component.yml")
            local("rm deploy_environment.env")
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
    print tabulate([latest] + releases, ["Name", "Release date", "Size (MiB)", "ETag"], tablefmt="plain")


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
        print ' '.join(autocomplete(main_args[1:], {i: components for i in range(1, len(main_args))}))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        if args.list:
            _list_releases(args.component)
        else:
            _release(args.component)


if __name__ == '__main__':
    main(sys.argv[1:])
