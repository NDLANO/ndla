#!/usr/bin/env python3
import sys
import argparse
from .pactstuff.Webhooks import Webhooks
from .pactstuff.Travis import Travis
from .pactstuff.CanIDeploy import CanIDeploy
from .ndla_utils import autocomplete, check_deploy_branch


def main(main_args):
    prog = "ndla pact"
    available_commands = {
        'update_webhooks': Webhooks,
        'update_travis_secrets': Travis,
        'can_i_deploy': CanIDeploy
    }

    def parse_args(args):
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing pact related tasks",
            epilog="""Examples: 
        $ {prog} update_webhooks        # Deletes and updates webhooks
        $ {prog} update_travis_secrets  # Deletes and reads pact secrets for every repo owned by NDLANO
            """.format(prog=prog),  # TODO: can-i-deploy example
            formatter_class=argparse.RawDescriptionHelpFormatter
        )

        if "--complete" in main_args:
            parser.add_argument('command', nargs='?', default=None, help='|'.join(list(available_commands.keys())))
        else:
            parser.add_argument('command', help='|'.join(list(available_commands.keys())))

        return parser.parse_known_args(args)

    args, unused_args = parse_args(main_args[1:])
    chosen_command = available_commands.get(args.command, None)

    if '--complete' in main_args:
        available_values = {1: list(available_commands.keys())}
        print(' '.join(autocomplete(main_args[1:], available_values)))
    else:
        check_deploy_branch()

    if chosen_command:
        c = chosen_command(args)
        if "--complete" in main_args:
            c.complete()
        elif chosen_command:
            c.start()


if __name__ == '__main__':
    main(sys.argv[1:])
