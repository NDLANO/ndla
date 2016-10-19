#!/usr/bin/env python
# coding:utf-8

import git
import os
from fabric.api import local
from fabric.context_managers import lcd

import ndla_settings as settings
from ndla_awscodedeploypush import Push
from ndla_utils import autocomplete2, get_components_for_environment, fail_with_message, milestone_message


def _get_available_components():
    # TODO: Må fjerne denne harde avhengigheten på test. Sannsynligvis bør miljøene smeltes sammen til én liste...
    return " ".join(get_components_for_environment("test"))


def _verify_clean_git_repo(component_dir):
    repo = git.Repo(component_dir)
    diff = repo.index.diff(None) + repo.index.diff('HEAD')
    if len(diff) > 0:
        raise RuntimeError("{} has uncommited changes. Aborting release.".format(component_dir))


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

        composefile_path = os.path.join(settings.environments_path, settings.test_environment, component)
        local("cp {}.yml {}/docker-compose.yml".format(composefile_path, codedeploy_path))
    with lcd(codedeploy_path):
        milestone_message("Uploading component to S3")
        s3_filename = "{}/{}.zip".format(component_name, head_commit_id)
        Push().push("{}/.".format(codedeploy_path), settings.s3_bucket_codedeploy_name, s3_filename)
        local("rm image.tar.gz")
        local("rm docker-compose.yml")
        local("rm deploy_environment.env")
    milestone_message("Component released")


def main(main_args):
    args = autocomplete2(args=main_args[1:],
                         description="Release a component.",
                         arg_acquisition_methods=[("component", _get_available_components)])

    # if this program call was for auto-completion purposes, exit program now.
    if args.complete:
        exit(0)

    _release(args.component)


if __name__ == '__main__':
    main(sys.argv[1:])
