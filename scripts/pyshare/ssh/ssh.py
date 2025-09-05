#!/usr/bin/env python
import argparse
from argparse import ArgumentParser

from .. import ndla_settings
from ..command import Command
from ..kubectl import Pods, format_pod_list
from ..ndla_utils import get_selection
from .nodes import SSHNodes
from .pods import SSHPods


class SSH(Command):
    available_commands: dict[str, type[Command]] = {
        "nodes": SSHNodes,
        "pods": SSHPods,
    }

    def start(self) -> None:
        chosen_command = self.available_commands.get(self.args.subcommand, None)
        if chosen_command:
            c = chosen_command(self.args)
            c.start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = SSH.help()
        parser.epilog = """Examples:
            $ {prog} ssh nodes test # Will ssh into a node in the test environment.
            $ {prog} ssh pods test -s audio-api # Will open a shell into a pod running audio-api
            """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands", description="valid subcommands", dest="subcommand"
        )

        for subcommand, commandclass in SSH.available_commands.items():
            subcommandparser = subparser.add_parser(
                name=subcommand,
                help=commandclass.help(),
            )
            commandclass.add_args(subcommandparser)

    @staticmethod
    def help() -> str:
        return "SSH into an instance in a specified environment"
