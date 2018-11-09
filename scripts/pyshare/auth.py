import argparse

import sys

from .auth0.Auth0 import Auth0
from .auth0.Clients import Clients
from .auth0.Rules import Rules
from .auth0.APIs import APIs
from .ndla_utils import autocomplete, milestone_message
from .auth0.Hooks import Hooks
from .auth0.Wt import Wt


def print_config(dry_run, verbose):
    milestone_message("Outputting auth0 configuration")
    Clients(Auth0()).print_config()
    Rules(Auth0()).print_config()
    APIs(Auth0()).print_config()
    Hooks(Wt()).print_config()


def config(dry_run, verbose):
    milestone_message("Configuring auth0 according to specification")
    APIs(Auth0()).config(dry_run, verbose)
    Clients(Auth0()).config(dry_run, verbose)
    Rules(Auth0()).config(dry_run, verbose)
    Hooks(Wt()).config(dry_run, verbose)


def main(main_args):
    available_commands = {'print_config': print_config,
                          'config': config}

    def parse_args(args):
        prog = "ndla auth"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing auth0 related tasks",
            epilog="""Examples:
        $ {prog} config # Configuring auth0 according to specification
        $ {prog} config -d # Configuring auth0 according to specification without actually altering anything
        $ {prog} config -v # Print extra debug info
        $ {prog} print_config # Outputting auth0 configuration.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(list(available_commands.keys())))
        parser.add_argument("-d", "--dry-run", action="store_true", help="Don't actually alter Auth0")
        parser.add_argument("-v", "--verbose", action="store_true", help="Print extra debug info")
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: list(available_commands.keys())}
        print(' '.join(autocomplete(main_args[1:], available_values)))
        return

    args = parse_args(main_args[1:])
    chosen_command = available_commands[args.command]
    chosen_command(args.dry_run, args.verbose)


if __name__ == '__main__':
    main(sys.argv[1:])
