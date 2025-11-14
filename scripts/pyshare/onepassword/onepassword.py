#!/usr/bin/env python
# coding:utf-8

import argparse

from ..command import Command

from .subcommands.decrypt import Decrypt


class OnePassword(Command):
    available_commands = {"decrypt": Decrypt}

    def start(self) -> None:
        chosen_command = self.available_commands.get(self.args.subcommand, None)
        if chosen_command:
            c = chosen_command(self.args)
            c.start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Perform 1password related tasks."
        parser.epilog = """Examples: 
            """
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands", description="valid subcommands", dest="subcommand"
        )

        for subcommand, commandclass in OnePassword.available_commands.items():
            subcommandparser = subparser.add_parser(
                subcommand, help=commandclass.help()
            )
            commandclass.add_args(subcommandparser)

    @staticmethod
    def help() -> str:
        return "Perform OnePassword related tasks."
