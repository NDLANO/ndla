from argparse import ArgumentParser
from typing import cast

from ruamel import yaml

from .command import Command
from .auth0.Auth0 import Auth0
from .auth0.Clients import Clients
from .auth0.APIs import APIs
from .auth0.Actions import Actions
from .auth0.Roles import Roles
from .ndla_utils import milestone_message, info_message, confirm
from .ndla_settings import auth0_config_file


def print_config(dry_run: bool, verbose: bool, env: str, auto_accept: bool) -> None:
    milestone_message("Auth0 config for environment {}".format(env))
    tenant = get_all_tenant_settings()[env]
    base_url, management_audience = tenant["base_url"], tenant["management_audience"]
    auth0_client = Auth0(management_audience, base_url, env)

    Clients(env, auth0_client, management_audience).print_config()
    APIs(auth0_client).print_config()


def config(dry_run: bool, verbose: bool, env: str, auto_accept: bool) -> None:
    milestone_message("Configuring auth0 for environment {}".format(env))

    if env == "prod" and not auto_accept:
        if not confirm(
            "You are about to alter Auth0 for prod! Are you sure you want to do this?"
        ):
            info_message("Ok.. Aborting")
            return

    tenant = get_all_tenant_settings()[env]
    base_url, management_audience = tenant["base_url"], tenant["management_audience"]
    auth0_client = Auth0(management_audience, base_url, env)

    APIs(auth0_client).config(dry_run, verbose)
    Clients(env, auth0_client, management_audience).config(dry_run, verbose)

    # Actions depend on Roles, so we need Roles to run before Actions.
    Roles(env, auth0_client).config(dry_run)
    Actions(env, auth0_client).config(dry_run)


def get_all_tenant_settings() -> dict[str, dict[str, str]]:
    with open(auth0_config_file, "r") as f:
        return cast(dict[str, dict[str, str]], yaml.safe_load(f)["tenants"])


def get_available_environments() -> list[str]:
    return list(get_all_tenant_settings().keys())


class Auth(Command):
    available_commands = {"print_config": print_config, "config": config}

    def start(self) -> None:
        if self.args.environment not in get_available_environments():
            print(
                "{env} is not a valid environment. Must be one of {envs}".format(
                    env=self.args.environment,
                    envs=", ".join(get_available_environments()),
                )
            )
            return

        chosen_command = self.available_commands[self.args.subcommand]
        chosen_command(
            self.args.dry_run,
            self.args.verbose,
            self.args.environment,
            self.args.auto_accept,
        )

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = "Script performing auth0 related tasks"
        parser.epilog = """Examples:
        $ {prog} config test # Configuring auth0 according to specification
        $ {prog} config test -d # Configuring auth0 according to specification without actually altering anything
        $ {prog} config test -v # Print extra debug info
        $ {prog} print_config test # Outputting auth0 configuration.
        """.format(prog=parser.prog)

        parser.add_argument(
            "subcommand", help="|".join(list(Auth.available_commands.keys()))
        )
        parser.add_argument(
            "environment", help="|".join(list(get_available_environments()))
        )
        parser.add_argument(
            "-d", "--dry-run", action="store_true", help="Don't actually alter Auth0"
        )
        parser.add_argument(
            "-v",
            "--verbose",
            action="count",
            help="Print extra debug info, can be specified multiple times.",
        )
        parser.add_argument(
            "-y",
            "--auto_accept",
            action="store_true",
            help="Auto-accepts altering in production.",
        )

    @staticmethod
    def help() -> str:
        return "Perform auth0 related tasks"
