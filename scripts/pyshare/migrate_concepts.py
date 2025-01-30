#!/usr/bin/env python3
import argparse

from .command import Command
from .concepts.migrate import MigrateConcepts
from .concepts.unpublish import UnpublishConcepts


class Concepts(Command):
    available_commands = {"migrate": MigrateConcepts, "unpublish": UnpublishConcepts}

    def start(self) -> None:
        chosen_command = self.available_commands.get(self.args.subcommand, None)
        if chosen_command:
            c = chosen_command(self.args)
            return c.start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Script performing concept related tasks."
        parser.epilog = """Examples:
    $ {prog} migrate test -f # Forcefully call migrate concepts endpoint
            """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands", description="valid subcommands", dest="subcommand"
        )

        for subcommand, commandclass in Concepts.available_commands.items():
            subcommandparser = subparser.add_parser(subcommand)
            commandclass.add_args(subcommandparser)

    @staticmethod
    def help() -> str:
        return "Migrate concepts command"
