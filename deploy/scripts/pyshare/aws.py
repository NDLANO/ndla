#!/usr/bin/env python3

from argparse import ArgumentParser, Namespace, RawTextHelpFormatter

from .aws_commands import (
    ApplyCommand,
    AssumeRoleCommand,
    DestroyCommand,
    InitCommand,
    KillServerCommand,
    PlanCommand,
    RefreshCommand,
    VersionsCommand,
)
from .command import Command
from .ndla_utils import env_folders, fail_with_message


def _validate_args(args: Namespace, available_commands: list[str]) -> None:
    if args.subcommand not in available_commands:
        fail_with_message(
            f"Invalid command: {args.subcommand}, valid commands are: {available_commands}"
        )

    components = getattr(args, "components", None)

    if components and len(components) != len(set(components)):
        fail_with_message(
            f"Invalid component list: {components}. Each component must be unique."
        )

    if not components:
        return

    if "all" in components:
        if len(components) > 1:
            fail_with_message(
                f"Invalid component list: {components}. If using 'all' it must be the only item."
            )


class Aws(Command):
    available_commands: dict[str, type[Command]] = {
        "plan": PlanCommand,
        "apply": ApplyCommand,
        "refresh": RefreshCommand,
        "init": InitCommand,
        "destroy": DestroyCommand,
        "killserver": KillServerCommand,
        "versions": VersionsCommand,
        "assumerole": AssumeRoleCommand,
    }

    def start(self) -> None:
        _validate_args(self.args, list(Aws.available_commands.keys()))

        if getattr(self.args, "no_deploy", False):
            self.args.components = []

        command_class = Aws.available_commands.get(self.args.subcommand)
        if not command_class:
            fail_with_message(
                f"Invalid command: {self.args.subcommand}. Valid commands are: {list(Aws.available_commands.keys())}"
            )

        command_instance = command_class(self.args)
        command_instance.start()

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = "Script for verifying an environment on amazon"
        parser.formatter_class = RawTextHelpFormatter
        parser.epilog = f"""Examples:
        $ {parser.prog} plan <env> # Check inconsistensies between environment-description and running environment <env>.
        $ {parser.prog} plan <env> -u <unit> # Only plan the Terragrunt unit <unit> in <env>.
        $ {parser.prog} destroy <env> # Removes all services in the environment <env>. Needs an additional yes-answer.
        $ {parser.prog} refresh <env> # Updates local cache of the running state in <env>.
        $ {parser.prog} apply <env> # Make environment <env> apply the description. Verify that all services are running, create non-existing services, and start non-running services.
        $ {parser.prog} apply <env> <comp_a> <comp_b> # In addition to apply, make sure an initial deployment of <comp_a> and <comp_b> are done.
        $ {parser.prog} apply <env> -n # Don't do any deploys of new components.
        $ {parser.prog} versions <env> # List the container versions for all servers.
        $ {parser.prog} versions <env> -w # Add the latest commit message and date to the list.
        $ {parser.prog} versions <env> -r # Show the date of the current release for each server.
        """

        subparsers = parser.add_subparsers(
            title="subcommands",
            description="valid subcommands",
            dest="subcommand",
        )
        subparsers.required = True

        for command_name, command in Aws.available_commands.items():
            subparser = subparsers.add_parser(
                command_name,
                help=command.help(),
            )
            env_arg = subparser.add_argument("env", help="Environment")
            env_arg.completer = (  # type: ignore[attr-defined]
                lambda **kwargs: env_folders(include_local=True)
            )
            command.add_args(subparser)

    @staticmethod
    def help() -> str:
        return "AWS related commands"
