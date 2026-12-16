import argparse
from typing import ClassVar

from ..command import Command
from .subcommands.apply import Apply
from .subcommands.bootstrap import Bootstrap
from .subcommands.export_certificates import ExportCertificates
from .subcommands.load_image import LoadImage


class K3d(Command):
    available_commands: ClassVar[dict[str, type[Command]]] = {
        "bootstrap": Bootstrap,
        "certificate-export": ExportCertificates,
        "load-image": LoadImage,
        "apply": Apply,
    }

    def start(self) -> None:
        chosen_command = self.available_commands.get(self.args.subcommand, None)
        if chosen_command:
            c = chosen_command(self.args)
            c.start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Perform k3d related tasks."
        parser.epilog = """Examples: 
            """
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands", description="valid subcommands", dest="subcommand"
        )

        for subcommand, commandclass in K3d.available_commands.items():
            subcommandparser = subparser.add_parser(
                subcommand, help=commandclass.help()
            )
            commandclass.add_args(subcommandparser)

    @staticmethod
    def help() -> str:
        return "Perform k3d related tasks."
