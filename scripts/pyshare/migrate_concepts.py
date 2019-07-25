#!/usr/bin/env python3
import sys
import argparse

from .ndla_utils import autocomplete, check_deploy_branch
from .concepts.migrate import MigrateConcepts


def main(main_args):
    prog = "ndla concepts"
    available_commands = {
        "migrate": MigrateConcepts
    }

    def parse_args(arguments):
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing concept related tasks.",
            epilog="""Examples:
            $ {prog} migrate test -f # Forcefully call migrate concepts endpoint
            """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )

        subparser = parser.add_subparsers(
            title="subcommands",
            description="valid subcommands",
            dest="command"
        )

        for subcommand, commandclass in available_commands.items():
            subcommandparser = subparser.add_parser(subcommand)
            if "--complete" not in main_args:
                commandclass.add_args(subcommandparser)

        return parser.parse_known_args(arguments)

    args, unused_args = parse_args(main_args[1:])
    chosen_command = available_commands.get(args.command, None)

    if '--complete' in main_args:
        available_values = {1: list(available_commands.keys())}
        if chosen_command:
            command_list = chosen_command.completion()
            if command_list:
                available_values.update({i: v for i, v in enumerate(command_list, start=2)})

        print(' '.join(autocomplete(main_args[1:], available_values)))
        return
    else:
        check_deploy_branch()

    if chosen_command:
        c = chosen_command(args)
        return c.start()


if __name__ == '__main__':
    main(sys.argv[1:])
