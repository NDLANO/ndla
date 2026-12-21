import argparse
from typing import ClassVar

from ..command import Command
from .subcommands.build import BuildIndex
from .subcommands.delete import DeleteIndexes
from .subcommands.update_replicas import UpdateReplicas


class Index(Command):
    available_commands: ClassVar[dict[str, type[Command]]] = {
        "build": BuildIndex,
        "delete": DeleteIndexes,
        "update-replicas": UpdateReplicas,
    }

    def start(self) -> None:
        chosen_command = self.available_commands.get(self.args.subcommand, None)
        if chosen_command:
            c = chosen_command(self.args)
            c.start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Perform index/elasticsearch related tasks."
        parser.epilog = """Examples: 
            """
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands", description="valid subcommands", dest="subcommand"
        )

        for subcommand, commandclass in Index.available_commands.items():
            subcommandparser = subparser.add_parser(
                subcommand, help=commandclass.help()
            )
            commandclass.add_args(subcommandparser)

    @staticmethod
    def help() -> str:
        return "Perform index/elasticsearch related tasks."
