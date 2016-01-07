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


def main(main_args):
    args = autocomplete2(args=main_args[1:],
                        description="Release a component.",
                        arg_acquisition_methods=[("component", get_available_components)])

    # if this program call was for auto-completion purposes, exit program now.
    if args.complete:
        exit(0)

    release(args.component)


if __name__ == '__main__':
    main(sys.argv[1:])

