#!/usr/bin/env python
# coding:utf-8

import os
import git
import ndla_settings as settings
from fabric.api import local
from fabric.context_managers import lcd
from ndla_utils import autocomplete2, get_components_for_environment


def get_available_components(args):
    return " ".join(get_components_for_environment("test"))


def verify_clean_git_repo(component_dir):
    repo = git.Repo(component_dir)
    diff = repo.index.diff(None) + repo.index.diff('HEAD')
    if len(diff) > 0:
        raise RuntimeError("{} has uncommited changes. Aborting release.".format(component_dir))


def release(component):
    print "Releasing component {}".format(component)
    component_dir = os.path.join(settings.ndla_home_path, component.replace("ndla/", ""))
    verify_clean_git_repo(component_dir)

    if os.path.isfile(os.path.join(component_dir, "release.sh")):
        with lcd(component_dir):
            local("./release.sh")

def new_release(component):
    print "Releasing component {}".format(component)
    component_name = component.replace("ndla/", "")
    component_dir = os.path.join(settings.ndla_home_path, component_name)
    codedeploy_path = settings.codedeploy_path
    verify_clean_git_repo(component_dir)

    if os.path.isfile(os.path.join(component_dir, "build.sh")):
        head_commit_id = git.Repo(component_dir).heads[0].commit.hexsha[:7]
        with lcd(component_dir):
            local("./build.sh {}".format(head_commit_id)) # Commit id of HEAD as tag
            local("docker save -o {}/image.tar {}:{}".format(codedeploy_path, component, head_commit_id))
            local("gzip -f {}/image.tar".format(codedeploy_path))

            with open("{}/deploy_environment.env".format(codedeploy_path), "w") as f:
                f.write("TAG=%s" % head_commit_id)

            composefile_path = os.path.join(settings.environments_path, settings.test_environment, component)
            local("cp {}.yml {}/docker-compose.yml".format(composefile_path, codedeploy_path))
        with lcd(codedeploy_path):
            s3_filename = "{}/init-{}.zip".format(component_name, head_commit_id)
            local("aws deploy push --region {} --application-name {} --s3-location s3://{}/{} --source .".format(settings.aws_region,
                                                                                                                 component_name,
                                                                                                                 settings.s3_bucket_codedeploy_name,
                                                                                                                 s3_filename))
            print("rm image.tar.gz")
            print("rm docker-compose.yml")

def main(main_args):
    args = autocomplete2(args=main_args[1:],
                        description="Release a component.",
                        arg_acquisition_methods=[("component", get_available_components)])

    # if this program call was for auto-completion purposes, exit program now.
    if args.complete:
        exit(0)

    # release(args.component)
    new_release(args.component)


if __name__ == '__main__':
    main(sys.argv[1:])

