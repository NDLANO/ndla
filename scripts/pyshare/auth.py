import argparse
import sys

from ndla_utils import autocomplete, milestone_message
from auth0.Auth0 import Auth0


def listconfig():
    milestone_message("Listing configuration from auth0")
    Auth0().listconfig()


def main(main_args):
    available_commands = {'listconfig': listconfig}

    def parse_args(args):
        prog = "ndla auth"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing auth0 related tasks",
            epilog="""Examples:
        $ {prog} listconfig # List current config of auth0.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(available_commands.keys()))
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: available_commands.keys()}
        print ' '.join(autocomplete(main_args[1:], available_values))
        return

    args = parse_args(main_args[1:])
    chosen_command = available_commands[args.command]
    chosen_command()


if __name__ == '__main__':
    main(sys.argv[1:])
