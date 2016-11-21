#!/usr/bin/env python
# coding:utf-8
import argparse
import git
import os
from fabric.api import local
from fabric.context_managers import lcd

import ndla_settings as settings
from ndla_awscodedeploypush import Push
from ndla_utils import get_components_for_environment, fail_with_message, milestone_message, autocomplete
from ssh_utils import SFTPClient

def _get_available_components():
    # TODO: Må fjerne denne harde avhengigheten på test. Sannsynligvis bør miljøene smeltes sammen til én liste...
    return " ".join(get_components_for_environment("test"))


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

        current_release_destination_dir = "%s" % (head_commit_id,)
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
    milestone_message("Releasing component {}".format(component))
    component_name = component.replace("ndla/", "")
    component_dir = os.path.join(settings.ndla_home_path, component_name)
    codedeploy_path = os.path.join(settings.environment_config_path, "codedeploy_app")
    _verify_clean_git_repo(component_dir)

    if not os.path.isfile(os.path.join(component_dir, "build.sh")):
        fail_with_message("Could not find file %s!" % (os.path.join(component_dir, "build.sh")))
    head_commit_id = git.Repo(component_dir).head.commit.hexsha[:7]
    with lcd(component_dir):
        milestone_message("Building component")
        local("./build.sh {}".format(head_commit_id))  # Commit id of HEAD as tag
        local("docker save -o {}/image.tar {}:{}".format(codedeploy_path, component, head_commit_id))
        local("gzip -f {}/image.tar".format(codedeploy_path))

        with open("{}/deploy_environment.env".format(codedeploy_path), "w") as f:
            f.write("TAG=%s\n" % head_commit_id)
            f.write("COMPONENT_NAME=%s\n" % (component_name))

        composefile_folder = os.path.join(settings.environments_path, settings.test_environment)
        local("cp {}.yml {}/docker-compose.yml".format(os.path.join(composefile_folder, component), codedeploy_path))
        local("cp {}/standard-component.yml {}/standard-component.yml".format(composefile_folder, codedeploy_path))

    if component == "ndla/migration-api":
        _release_migration_api(codedeploy_path, head_commit_id)
    else:
        with lcd(codedeploy_path):
            milestone_message("Uploading component to S3")
            s3_filename = "{}/{}.zip".format(component_name, head_commit_id)
            Push().push("{}/.".format(codedeploy_path), settings.s3_bucket_codedeploy_name, s3_filename)
            local("rm image.tar.gz")
            local("rm docker-compose.yml")
            local("rm standard-component.yml")
            local("rm deploy_environment.env")
    milestone_message("Component released")


def main(main_args):
    components = get_components_for_environment('test')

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
        return parser.parse_args(args)

    if '--complete' in main_args:
        print ' '.join(autocomplete(main_args[1:], {1: components}))
    else:
        args = parse_args(main_args[1:])
        _release(args.component)


if __name__ == '__main__':
    main(sys.argv[1:])
