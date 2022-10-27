#!/usr/bin/env python3

import argparse
import sys

from .ndla_utils import autocomplete, check_deploy_branch
from .env_commands.kubeconfig import KubeConfig
from .env_commands.vars import Vars


def main(main_args):
    available_commands = {
        'vars': Vars,
        'kubeconfig': KubeConfig
    }

    def parse_args(args):
        prog = "ndla env"
        examples = [x.example(prog + " " + k) for k, x in available_commands.items()]
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Do stuff related to environment :^)",
            epilog="""Examples:
        {examples}
        """.format(examples='\n'.join(examples)),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        subparser = parser.add_subparsers(
            title="subcommands",
            description="valid subcommands",
            dest="command"
        )

        for subcommand, commandclass in available_commands.items():
            subcommandparser = subparser.add_parser(subcommand, help=commandclass.help())
            if "--complete" not in main_args:
                commandclass.add_args(subcommandparser)

        return parser.parse_known_args(args)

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
