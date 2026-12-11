import argparse
from typing import ClassVar

from ..command import Command
from .sessions import DevList, DevStop
from .tunnel import DevTunnel


class Dev(Command):
    available_commands: ClassVar[dict[str, type[Command]]] = {
        "tunnel": DevTunnel,
        "list": DevList,
        "stop": DevStop,
    }

    def start(self) -> None:
        chosen_command = self.available_commands.get(self.args.subcommand, None)
        if chosen_command:
            chosen_command(self.args).start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = Dev.help()
        parser.epilog = f"""Examples:
            $ cd <your ndla checkout>
            $ {parser.prog} tunnel article-api graphql-api --frontend
                Builds and starts article-api and graphql-api from your checkout with test's
                configuration, sends their traffic in test to them, and starts ndla-frontend on
                localhost:3001 against your graphql-api.
            $ {parser.prog} tunnel draft-api:30022 --attach
                Waits for the draft-api you start yourself on localhost:30022, e.g. in IntelliJ.
            $ {parser.prog} list
            $ {parser.prog} stop --mine
            """
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands", description="valid subcommands", dest="subcommand"
        )
        for subcommand, command_class in Dev.available_commands.items():
            subcommand_parser = subparser.add_parser(
                name=subcommand, help=command_class.help()
            )
            command_class.add_args(subcommand_parser)

    @staticmethod
    def help() -> str:
        return "Point the test environment at a server running on your laptop"
