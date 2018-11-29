#!/usr/bin/env python3
import sys
import argparse
from .pactstuff.Webhooks import update_webhooks
from .pactstuff.Travis import update_travis_secrets
from .ndla_utils import autocomplete, check_deploy_branch


def main(main_args):
    available_commands = {
        'update_webhooks': update_webhooks,
        'update_travis_secrets': update_travis_secrets
    }

    def parse_args(args):
        prog = "ndla pact"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing pact related tasks",
            epilog="""Examples: 
        $ {prog} update_webhooks # Deletes and updates webhooks
            """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(list(available_commands.keys())))
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: list(available_commands.keys())}
        print(' '.join(autocomplete(main_args[1:], available_values)))
        return
    else:
        check_deploy_branch()

    args = parse_args(main_args[1:])
    chosen_command = available_commands[args.command]
    chosen_command(args)


if __name__ == '__main__':
    main(sys.argv[1:])
