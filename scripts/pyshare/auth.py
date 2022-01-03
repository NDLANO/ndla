import argparse
import sys
from ruamel import yaml

from .auth0.Auth0 import Auth0
from .auth0.Clients import Clients
from .auth0.Rules import Rules
from .auth0.APIs import APIs
from .auth0.Actions import Actions
from .auth0.Roles import Roles
from .ndla_utils import autocomplete, milestone_message, info_message, confirm
from .ndla_settings import auth0_config_file


def print_config(dry_run, verbose, env):
    milestone_message("Auth0 config for environment {}".format(env))
    tenant = get_all_tenant_settings()[env]
    base_url, management_audience = tenant["base_url"], tenant["management_audience"]
    auth0_client = Auth0(management_audience, base_url, env)

    Clients(env, auth0_client, management_audience).print_config()
    Rules(env, auth0_client).print_config()
    APIs(auth0_client).print_config()

def config(dry_run, verbose, env):
    milestone_message("Configuring auth0 for environment {}".format(env))
    if env == "prod" and not confirm("You are about to alter Auth0 for prod! Are you sure you want to do this?"):
        info_message("Ok.. Aborting")
        return

    tenant = get_all_tenant_settings()[env]
    base_url, management_audience = tenant["base_url"], tenant["management_audience"]
    auth0_client = Auth0(management_audience, base_url, env)

    # APIs(auth0_client).config(dry_run, verbose)
    # Clients(env, auth0_client, management_audience).config(dry_run, verbose)
    # Rules(env, auth0_client).config(dry_run, verbose)

    # Actions depend on Roles, so we need Roles to run before Actions.
    # Roles(env, auth0_client).config(dry_run)
    Actions(env, auth0_client).config(dry_run)

def get_all_tenant_settings():
    with open(auth0_config_file, "r") as f:
        return yaml.safe_load(f)["tenants"]

def get_available_environments():
    return get_all_tenant_settings().keys()

def main(main_args):
    available_commands = {'print_config': print_config,
                          'config': config}

    def parse_args(args):
        prog = "ndla auth"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing auth0 related tasks",
            epilog="""Examples:
        $ {prog} config test # Configuring auth0 according to specification
        $ {prog} config test -d # Configuring auth0 according to specification without actually altering anything
        $ {prog} config test -v # Print extra debug info
        $ {prog} print_config test # Outputting auth0 configuration.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument("command", help="|".join(list(available_commands.keys())))
        parser.add_argument("environment", help="|".join(list(get_available_environments())))
        parser.add_argument("-d", "--dry-run", action="store_true", help="Don't actually alter Auth0")
        parser.add_argument("-v", "--verbose", action="count", help="Print extra debug info, can be specified multiple times.")
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: list(available_commands.keys())}
        print(' '.join(autocomplete(main_args[1:], available_values)))
        return

    args = parse_args(main_args[1:])
    if args.environment not in get_available_environments():
        print("{env} is not a valid environment. Must be one of {envs}".format(env=args.environment, envs=", ".join(get_available_environments())))
        return 1

    chosen_command = available_commands[args.command]
    chosen_command(args.dry_run, args.verbose, args.environment)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
