# -*- coding: UTF-8 -*-
from __future__ import annotations

import difflib
import json
import os
import random
import re
import shlex
import string
import sys
import traceback
from argparse import Namespace
from collections.abc import Generator
from shutil import which
from subprocess import PIPE, Popen
from types import TracebackType
from typing import TYPE_CHECKING, Any, NoReturn

from git import GitCommandError, InvalidGitRepositoryError, NoSuchPathError, Repo
from termcolor import colored

from . import ndla_settings as settings
from .logger import logger
from .onepassword.files import local_docker_config_file

# TODO: Maybe try to restructure the code so we don't have to avoid cyclic references like this
if TYPE_CHECKING:
    from typing import Self


def running_on_ci() -> bool:
    ci_env = os.environ.get("CI", "false").lower().strip()
    return ci_env != "false"


def check_deploy_branch(args: Namespace) -> None:
    if settings.runtime_env != "local" or running_on_ci():
        return

    try:
        repo = Repo(settings.ndla_deploy_path, search_parent_directories=True)
    except (InvalidGitRepositoryError, NoSuchPathError):
        return
    if repo.working_tree_dir is None:
        return

    # Only `aws apply` fetches, and asks before it continues. Other commands compare with
    # origin/main as `git fetch` or `jj git fetch` last left it.
    is_aws_apply = args.command == "aws" and args.subcommand == "apply"
    if is_aws_apply:
        try:
            repo.git.fetch("--quiet", "origin", "main")
        except GitCommandError:
            warning_message(
                "Could not fetch 'main' from origin, comparing with your local 'origin/main'."
            )

    working_tree_dir = os.path.realpath(repo.working_tree_dir)
    watched_dirs = [
        os.path.relpath(os.path.realpath(path), working_tree_dir)
        for path in (settings.ndla_deploy_path, settings.tofu_dir)
    ]
    try:
        commits_behind = int(
            repo.git.rev_list("--count", "HEAD..origin/main", "--", *watched_dirs)
        )
    except GitCommandError:
        return

    if commits_behind > 0:
        output = " ".join(
            [
                colored("WARNING: 'origin/main' has", "yellow"),
                colored(str(commits_behind), "yellow", attrs=["bold"]),
                colored("commit(s) in", "yellow"),
                colored(
                    " and ".join(f"{d}/" for d in watched_dirs),
                    "yellow",
                    attrs=["bold"],
                ),
                colored("that your checkout doesn't have.", "yellow"),
            ]
        )
        print("\n" + output, file=sys.stderr)

        if is_aws_apply and not confirm("Do you want to continue?", default=False):
            sys.exit(1)


def env_folders(include_local: bool = False) -> list[str]:
    envs = [
        name
        for name in os.listdir(settings.tofu_live_dir)
        if os.path.isfile(os.path.join(settings.tofu_live_dir, name, "env.hcl"))
    ]
    if include_local:
        envs.extend(settings.local_environments)
        envs.extend(settings.environment_aliases.keys())
    return envs


def get_all_local_components() -> list[str]:
    components_config = local_docker_config_file.yaml_content
    return list(components_config["services"].keys())


def get_all_db_components() -> list[str]:
    return get_all_local_components() + settings.non_local_db_components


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


def fail_with_message(message: Any) -> NoReturn:
    print(colored(f">>> {message}", "red"))
    sys.exit(1)


def error_message(message: Any) -> None:
    if logger is not None:
        logger.error(message)
    else:
        print(colored(f">>> {message}", "red"))


def milestone_message(message: Any) -> None:
    if logger is not None:
        logger.info(message)
    else:
        print(colored(f">>> {message}", "green"))


def warning_message(message: Any) -> None:
    if logger is not None:
        logger.warn(message)
    else:
        print(colored(f">>> {message}", "yellow"))


def info_message(message: Any, bold: bool = False) -> None:
    if logger is not None:
        logger.info(message)
    else:
        attrs = ["bold"] if bold else []
        print(colored(f">>> {message}", "white", None, attrs))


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

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_type and exc_val and exc_tb:
            traceback.print_tb(exc_tb)
            print(exc_val)

        if self.verbose:
            info_message(f"Leaving directory {self.path}")
        os.chdir(self.old_path)

    def __create_if_not_exists(self) -> None:
        if not os.path.exists(self.path):
            os.makedirs(self.path)

    def __enter__(self) -> Self:
        if self.verbose:
            info_message(f"Entering directory {self.path}")
        if self.create_if_not_exists:
            self.__create_if_not_exists()

        self.old_path = os.getcwd()
        os.chdir(self.path)
        return self


def get_selection(message: str, start: int, end: int, default: int = 0) -> int:
    """Make the user select a number in the range start-end.
    If the user passes an empty line, default is returned"""

    try:
        print(f"{message} ({start}-{end})[{default}]:", end=" ")
        text_input = input()
        selection = default if len(text_input) == 0 else int(text_input)

        if selection > end or selection < start:
            print(f"Enter a number between {start} and {end}")
            sys.exit(1)

        return selection
    except ValueError:
        fail_with_message(f"Invalid input, enter a number between {start} and {end}")


def confirm(msg: str, default: bool = False) -> bool:
    default_str = "Y/n" if default else "y/N"
    res = input(f"{msg} [{default_str}]: ").lower()
    return res == "yes" or res == "y" or res == "" and default


def environment_is_correctly_set_up() -> bool:
    is_missing_deploy_var = not os.environ.get("NDLA_DEPLOY")
    if is_missing_deploy_var:
        error_message("Missing NDLA_DEPLOY environment variable")

    required_programs = ["kubectl", "tofu", "terragrunt"]
    missing_programs = [
        program for program in required_programs if which(program) is None
    ]

    is_missing_programs = len(missing_programs) > 0
    if is_missing_programs:
        error_message(
            f"Missing program(s) need to be installed: {', '.join(missing_programs)}"
        )

    return not (is_missing_deploy_var or is_missing_programs)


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
