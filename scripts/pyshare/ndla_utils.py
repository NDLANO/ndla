# -*- coding: UTF-8 -*-
from __future__ import annotations

import os
import random
import re
import string

import sys
import shlex
import threading
from argparse import Namespace
from typing import Any, Generator

from ruamel import yaml
import json
import traceback
from git import Repo
from termcolor import colored
from shutil import which
from subprocess import Popen, PIPE
import difflib

from typing import TYPE_CHECKING
from . import ndla_settings as settings
from .ndla_settings import logger

# TODO: Maybe try to restructure the code so we don't have to avoid cyclic references like this
if TYPE_CHECKING:
    from .componentinfo import ComponentInfo
    from typing_extensions import Self


def get_local_bind_port(component: ComponentInfo) -> int:
    with open(settings.local_docker_config_file, "r") as stream:
        yamlcontent = yaml.safe_load(stream)
        return int(
            yamlcontent["services"][component.component_name]["ports"][0].split(":")[0]
        )


def check_deploy_branch(args: Namespace) -> None:
    # If the command is `aws apply` we execute the check synchronously
    # And prompt if the user wants to continue, otherwise this check happens async
    do_sync = args.command == "aws" and args.subcommand == "apply"

    def _check_branch_sync() -> None:
        if settings.runtime_env == "local":
            deploy_repo_path = "{}/deploy".format(os.environ["NDLA_HOME"])
            repo = Repo(path=deploy_repo_path)
            git = repo.git

            git.remote("update")
            branches = git.branch().split("\n")
            current_branch = [x for x in branches if "*" in x][0].strip("*").strip()
            commits_behind = int(
                git.rev_list("--left-right", "--count", "origin/master...@").split(
                    "\t"
                )[0]
            )

            if commits_behind > 0:
                output = " ".join(
                    [
                        colored("WARNING: Your current", "yellow"),
                        colored("deploy", "yellow", attrs=["bold"]),
                        colored("branch '{}' is".format(current_branch), "yellow"),
                        colored("{}".format(commits_behind), "yellow", attrs=["bold"]),
                        colored("commits behind 'master'.", "yellow"),
                    ]
                )
                print("\n" + output, file=sys.stderr)

                if do_sync and not confirm("Do you want to continue?", default=False):
                    sys.exit(1)

    if do_sync:
        _check_branch_sync()
    else:
        t = threading.Thread(target=_check_branch_sync)
        t.start()


def env_folders(include_local: bool = False) -> list[str]:
    envs = []
    for name in os.listdir(settings.terraform_kubernetes_dir):
        if os.path.isdir(
            os.path.join(settings.terraform_kubernetes_dir, name)
        ) and name not in ["environment", "kubernetes", "auth0"]:
            envs.append(name)
    if include_local:
        envs.extend(settings.local_environments)
    return envs


def environment_state_path(environment: str) -> str:
    return os.path.join(settings.environments_path, environment)


def get_all_local_components() -> list[str]:
    components_config = yaml.safe_load(open(settings.local_docker_config_file, "r"))
    return list(components_config["services"].keys())


def get_all_chart_components() -> list[str]:
    return next(os.walk(settings.charts_path))[1]


def get_component_in_current_dir() -> str:
    curdir = os.getcwd()
    containingdir = os.path.dirname(curdir)
    return os.path.relpath(curdir, containingdir)


def run_local(
    command: str,
    env_vars: dict[str, str] | None = None,
    print_stderr_on_error: bool = True,
) -> int:
    if not env_vars:
        env_vars = {}
    proc = Popen(
        shlex.split(command), stdout=PIPE, stderr=PIPE, env={**os.environ, **env_vars}
    )
    out_bytes, err_bytes = proc.communicate()
    out, err = (str(out_bytes, "utf-8"), str(err_bytes, "utf-8"))

    code = proc.returncode

    if out:
        print(out)
    if code != 0 and print_stderr_on_error:
        print(err)

    return code


def password_with_length(length: int) -> str:
    return "".join(
        random.choice(string.ascii_letters + string.digits) for _ in list(range(length))
    )


def random_string(length: int) -> str:
    return password_with_length(length)


_INVALID_TAG_CHARS = re.compile(r"[^a-z0-9_.-]+")
_TAG_SEPARATOR_RE = re.compile(r"[-_.]{2,}")


def sanitize_docker_tag(tag: str | None) -> str:
    """Return a Docker-compatible tag derived from ``tag``.

    Lower-case input, replace path separators with hyphens, collapse duplicate
    separators, and drop leading/trailing punctuation. Returns an empty string if
    the result would be empty after sanitisation.
    """

    if not tag:
        return ""

    sanitized = tag.strip().lower().replace("/", "-")
    sanitized = _INVALID_TAG_CHARS.sub("-", sanitized)
    sanitized = _TAG_SEPARATOR_RE.sub("-", sanitized)
    sanitized = sanitized.strip(".-_")

    return sanitized[:128]


def fail_with_message(message: Any) -> None:
    print(colored(">>> {}".format(message), "red"))
    exit(1)


def error_message(message: Any) -> None:
    if logger is not None:
        logger.error(message)
    else:
        print(colored(">>> {}".format(message), "red"))


def milestone_message(message: Any) -> None:
    if logger is not None:
        logger.info(message)
    else:
        print(colored(">>> {}".format(message), "green"))


def warning_message(message: Any) -> None:
    if logger is not None:
        logger.warn(message)
    else:
        print(colored(">>> {}".format(message), "yellow"))


def info_message(message: Any, bold: bool = False) -> None:
    if logger is not None:
        logger.info(message)
    else:
        attrs = ["bold"] if bold else []
        print(colored(">>> {}".format(message), "white", None, attrs))


def print_json(message: Any, verbose: bool) -> None:
    if verbose:
        print(json.dumps(message, indent=2, separators=(",", ": ")))
    else:
        print(json.dumps(message))


class cd:
    def __init__(
        self, path: str, verbose: bool = False, create_if_not_exists: bool = False
    ):
        self.verbose = verbose
        self.create_if_not_exists = create_if_not_exists
        self.path = os.path.expanduser(path)

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if exc_type and exc_val and exc_tb:
            traceback.print_tb(exc_tb)
            print(exc_val)

        if self.verbose:
            info_message("Leaving directory {}".format(self.path))
        os.chdir(self.old_path)

    def __create_if_not_exists(self) -> None:
        if not os.path.exists(self.path):
            os.makedirs(self.path)

    def __enter__(self) -> Self:
        if self.verbose:
            info_message("Entering directory {}".format(self.path))
        if self.create_if_not_exists:
            self.__create_if_not_exists()

        self.old_path = os.getcwd()
        os.chdir(self.path)
        return self


def get_selection(message: str, start: int, end: int, default: int = 0) -> int:
    """Make the user select a number in the range start-end.
    If the user passes an empty line, default is returned"""

    try:
        print("{} ({}-{})[{}]:".format(message, start, end, default), end=" ")
        text_input = input()
        selection = default if len(text_input) == 0 else int(text_input)

        if selection > end or selection < start:
            print("Enter a number between %d and %d" % (start, end))
            sys.exit(1)

        return selection
    except ValueError:
        fail_with_message(
            "Invalid input, enter a number between %d and %d" % (start, end)
        )
        return -1


def confirm(msg: str, default: bool = False) -> bool:
    default_str = "Y/n" if default else "y/N"
    res = input("{msg} [{default}]: ".format(msg=msg, default=default_str)).lower()
    return res == "yes" or res == "y" or res == "" and default


def environment_is_correctly_set_up() -> bool:
    is_missing_deploy_var = not os.environ.get("NDLA_DEPLOY")
    if is_missing_deploy_var:
        error_message("Missing NDLA_DEPLOY environment variable")

    required_programs = ["kubectl", "aws-iam-authenticator", "helm", "terraform"]
    missing_programs = [
        program for program in required_programs if which(program) is None
    ]

    is_missing_programs = len(missing_programs) > 0
    if is_missing_programs:
        error_message(
            f"Missing program(s) need to be installed: {', '.join(missing_programs)}"
        )

    is_missing_helm_plugins = True
    if "helm" not in missing_programs:
        p = Popen(shlex.split("helm plugin list"), stdout=PIPE)
        if p.wait() != 0:
            error_message("Failed to fetch installed helm plugins!")
            return False

        if not p.stdout:
            raise Exception("Failed to fetch installed helm plugins!")
        plugins = {
            row.decode("utf-8").split("\t")[0]
            for row in p.stdout.read().splitlines()[1:]
        }
        required_helm_plugins = {"cm-push"}
        missing_helm_plugins = required_helm_plugins - plugins

        is_missing_helm_plugins = len(missing_helm_plugins) > 0
        if is_missing_helm_plugins:
            error_message(f"Missing helm plugins: {', '.join(missing_helm_plugins)}")

    return not (is_missing_deploy_var or is_missing_programs or is_missing_helm_plugins)


def unified_diff(before: Any, after: Any, filename: str) -> Generator[Any, Any, Any]:
    diff = difflib.unified_diff(before, after, fromfile=filename, tofile=filename)
    for line in diff:
        if line.startswith("+"):
            yield colored(line, "green")
        elif line.startswith("-"):
            yield colored(line, "red")
        elif line.startswith("^"):
            yield colored(line, "blue")
        else:
            yield line


def get_evenly_spaced_chunks(
    big_array: list[Any], chunks_length: int
) -> list[list[Any]]:
    n = max(1, chunks_length)
    return [big_array[i : i + n] for i in range(0, len(big_array), n)]
