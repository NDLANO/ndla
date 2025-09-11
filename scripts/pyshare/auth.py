from argparse import ArgumentParser
import datetime
from subprocess import call

from . import terraform_utils
from .command import Command
from .ndla_boto3 import AWSClient
from .ndla_utils import milestone_message, cd, fail_with_message, env_folders


def config(env: str) -> None:
    milestone_message("Configuring auth0 for environment {}".format(env))

    with AWSClient(env):
        tf_path = terraform_utils.terraform_env_dir(env, "auth0")
        terraform_utils.initialize_terraform(tf_path)
        with cd(tf_path, verbose=True):
            return_code = call(["terraform", "apply"])
            if return_code != 0:
                fail_with_message(
                    "Terraform apply failed with non-zero exit code for auth0 configuration."
                )

        milestone_message("Time: {}".format(datetime.datetime.now().time().isoformat()))


def init(env: str) -> None:
    milestone_message(
        "Updating local auth0 dependencies for environment {}".format(env)
    )

    with AWSClient(env):
        tf_path = terraform_utils.terraform_env_dir(env, "auth0")
        terraform_utils.initialize_terraform(tf_path)
        with cd(tf_path, verbose=True):
            return_code = call(["terraform", "init", "-upgrade"])
            if return_code != 0:
                fail_with_message(
                    "Terraform apply failed with non-zero exit code for auth0 initialization."
                )

        milestone_message("Time: {}".format(datetime.datetime.now().time().isoformat()))


class Auth(Command):
    available_commands = {"config": config, "init": init}

    def start(self) -> None:
        chosen_command = self.available_commands[self.args.subcommand]
        chosen_command(self.args.environment)

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = "Script performing auth0 related tasks"
        parser.epilog = """Examples:
        $ {prog} config test # Configuring auth0 according to specification
        $ {prog} init test # Updating local auth0 dependencies
        """.format(prog=parser.prog)

        subcommand_choices = list(Auth.available_commands.keys())

        parser.add_argument("subcommand", choices=subcommand_choices)
        parser.add_argument("environment", help="environment", choices=env_folders())

    @staticmethod
    def help() -> str:
        return "Perform auth0 related tasks"
