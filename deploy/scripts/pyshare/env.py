import argparse
from typing import ClassVar

from .command import Command
from .env_commands.kubeconfig import KubeConfig
from .env_commands.vars import Vars


class Env(Command):
    available_commands: ClassVar[dict[str, type[Command]]] = {
        "vars": Vars,
        "kubeconfig": KubeConfig,
    }

    def start(self) -> None:
        chosen_command = self.available_commands.get(self.args.subcommand)
        if chosen_command:
            c = chosen_command(self.args)
            return c.start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        examples = [
            x.example(parser.prog + " " + k) for k, x in Env.available_commands.items()
        ]
        parser.formatter_class = argparse.RawTextHelpFormatter
        parser.description = "Do stuff related to environment :^)"
        parser.epilog = """Examples:
  {examples}
        """.format(examples="\n  ".join(examples))

        subparser = parser.add_subparsers(
            title="subcommands",
            description="valid subcommands",
            dest="subcommand",
        )

        for command_name, command in Env.available_commands.items():
            subcmd_parser = subparser.add_parser(command_name, help=command.help())
            command.add_args(subcmd_parser)

    @staticmethod
    def help() -> str:
        return "Get environment variables for component"
