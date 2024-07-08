import argparse

from .Kong.Forward import Forward

from .Kong.GenerateSecrets import GenerateSecrets
from .command import Command
from .Kong.GenerateConfig import GenerateConfig


available_commands = {
    "generate_config": GenerateConfig,
    "create_secrets": GenerateSecrets,
    "forward": Forward,
}


class Kong(Command):
    def start(self) -> None:
        chosen_command = available_commands[self.args.subcommand]
        if chosen_command(self.args):
            c = chosen_command(self.args)
            return c.start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Script performing migration related tasks. From old aws environments to k8s environments."
        parser.epilog = """Examples: 
            $ '{prog} generate_config test' to create kong config for test environment
            $ '{prog} generate_config test --update-uuids' to create kong config for test environment and update uuids
            $ '{prog} generate_config test --update-uuid-for-service service1 service2' to create kong config for test environment and update uuids for service1 and service2
            $ '{prog} create_secrets all' to create environment secrets for all environments
            $ '{prog} create_secrets test' to create environment secrets for test environment
            $ '{prog} forward test' to forward kong admin api to local port
            """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands", description="valid subcommands", dest="subcommand"
        )

        for subcommand, commandclass in available_commands.items():
            subcommandparser = subparser.add_parser(
                subcommand, help=commandclass.help()
            )
            commandclass.add_args(subcommandparser)

    @staticmethod
    def help() -> str:
        return "Perform Kong declerative config related tasks"
