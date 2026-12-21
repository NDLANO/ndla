#!/usr/bin/env python3
# PYTHON_ARGCOMPLETE_OK
import argparse
import importlib
import os
import sys
from typing import cast

import argcomplete

from pyshare.command import Command
from pyshare.exceptions import NdlaError
from pyshare.test_utils import is_pytest

# NOTE: To keep startup fast, we avoid importing heavy modules here.
# We define a lightweight registry that maps subcommand names to their
# import path and class name. Help strings are kept lightweight here to
# avoid importing each module just to construct help text.

type CommandDict = dict[str, CmdRef]


class CmdRef:
    """A reference to a command class, including its module path, class name, and help text."""

    module_path: str
    class_name: str
    help_text: str

    def __init__(self, module_path: str, class_name: str, help_text: str) -> None:
        self.module_path = module_path
        self.class_name = class_name
        self.help_text = help_text


# fmt: off
available_commands: CommandDict = {
    "articles":           CmdRef("pyshare.articles", "Articles", "scripts related to searching articles"),
    "aws":                CmdRef("pyshare.aws", "Aws", "AWS related commands"),
    "benchmark":          CmdRef("pyshare.benchmark", "Benchmark", "Benchmarking commands"),
    "concepts":           CmdRef("pyshare.concept", "Concepts", "Concepts command"),
    "deploy":             CmdRef("pyshare.deploy", "Deploy", "Deploy a component to the given environment"),
    "dev":                CmdRef("pyshare.dev.dev", "Dev", "Point the test environment at a server running on your laptop"),
    "diff":               CmdRef("pyshare.diff", "Diff", "Perform diffing including encrypted files"),
    "env":                CmdRef("pyshare.env", "Env", "Get environment variables for component"),
    "filepublish":        CmdRef("pyshare.publishArticlesFromFile", "PublishArticlesFromFile", "Publish article ids in provided file"),
    "forward":            CmdRef("pyshare.forward", "Forward", "Perform port forwarding related tasks"),
    "index":              CmdRef("pyshare.index.index", "Index", "Perform index/elasticsearch related tasks."),
    "imagevariants":      CmdRef("pyshare.image_variants", "ImageVariants", "Run standalone image variant generation for image-api as a kubernetes job"),
    "k3d":                CmdRef("pyshare.k3d.k3d", "K3d", "Perform k3d related tasks."),
    "link":               CmdRef("pyshare.link", "Link", "Link local packages from frontend-packages to target application"),
    "melody":             CmdRef("pyshare.melody", "Melody", "show javamelody information for an instance in a specified environment"),
    "migrate":            CmdRef("pyshare.migrate", "Migrate", "Script performing migration related tasks."),
    "disablebrightcove":  CmdRef("pyshare.disable_brightcove", "DisableBrightcove", "Disables brightcove videos"),
    "populatebrightcove": CmdRef("pyshare.populate_brightcove", "PopulateBrightcove", "Update brightcove videos with text files"),
    "release":            CmdRef("pyshare.release.release", "Release", "Releases a component"),
    "secrets":            CmdRef("pyshare.remote_secrets", "RemoteSecrets", "Get secrets for a component"),
    "op":                 CmdRef("pyshare.onepassword.onepassword", "OnePassword", "1Password related commands"),
    "sitemap":            CmdRef("pyshare.sitemap", "SitemapCmd", "Generate sitemapfiles for a specified environment"),
    "ssh":                CmdRef("pyshare.ssh.ssh", "SSH", "SSH into an instance in a specified environment"),
    "roll":               CmdRef("pyshare.roll_nodes", "RollNodes", "Script performing rolling nodes within an environment."),
    "logs":               CmdRef("pyshare.logs.logs", "Logs", "Print logs for a service in some environment"),
}
# fmt: on


def __load_environment() -> None:
    from shutil import which

    from termcolor import colored

    from pyshare.onepassword.util.env import load_env

    if which("op") is None:
        print(
            colored(
                ">>> Missing required 'op' binary for 1Password integration.", "red"
            )
        )
        print(
            colored(
                ">>> See: https://developer.1password.com/docs/cli/get-started/", "red"
            )
        )
        sys.exit(1)
    load_env()


def _load_command(command_name: str, cmds: CommandDict) -> type[Command]:
    spec = cmds.get(command_name)
    if not spec:
        raise NdlaError(
            f"Unknown command: {command_name}, not found in [{cmds.keys()}]"
        )

    if not is_pytest():
        __load_environment()

    module = importlib.import_module(spec.module_path)
    return cast(type[Command], getattr(module, spec.class_name))


def get_chosen_command() -> str | None:
    argv = sys.argv[1:]
    for a in argv:
        if a in available_commands:
            return a
    is_autocompleting = bool(
        os.environ.get("_ARGCOMPLETE") or os.environ.get("ARGCOMPLETE_ACTIVE")
    )

    if is_autocompleting:
        comp_line = os.environ.get("COMP_LINE", "")
        for token in comp_line.split():
            if token in available_commands:
                return token
    return None


def setup_subcommand_parser_and_load_command(
    parser: argparse.ArgumentParser,
) -> type[Command] | None:
    chosen = get_chosen_command()
    command_class: type[Command] | None = None
    subparser = parser.add_subparsers(
        title="subcommands", description="valid subcommands", dest="command"
    )
    for name, unloaded_cmd in available_commands.items():
        if name != chosen:
            subparser.add_parser(name, help=unloaded_cmd.help_text)
            continue

        command_class = _load_command(name, available_commands)
        subcmd_parser = subparser.add_parser(name, help=unloaded_cmd.help_text)
        subcmd_parser.description = unloaded_cmd.help_text
        command_class.add_args(subcmd_parser)

    argcomplete.autocomplete(parser, always_complete_options=False)
    return command_class


def _check_deploy_branch(args: argparse.Namespace) -> None:
    from pyshare.ndla_utils import check_deploy_branch

    check_deploy_branch(args)


def _resolve_environment_aliases(args: argparse.Namespace) -> None:
    """Expand environment aliases (e.g. 'k3d' -> 'k3d-ndlalocal') in-place.

    Applied centrally so every command (deploy, migrate, ...) accepts the
    shorthand regardless of which argument name holds the environment."""
    from pyshare import ndla_settings as settings

    for attr in ("environment", "from_environment", "to_environment", "env"):
        value = getattr(args, attr, None)
        if isinstance(value, str):
            setattr(args, attr, settings.resolve_environment(value))


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="ndla",
        description="CLI to manage NDLA project.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    command_class = setup_subcommand_parser_and_load_command(parser)
    args = parser.parse_args()

    if args.command in available_commands:
        if command_class is None:
            command_class = _load_command(args.command, available_commands)

        _resolve_environment_aliases(args)
        _check_deploy_branch(args)
        c = command_class(args)
        return c.start()

    parser.print_help()


if __name__ == "__main__":
    main()
