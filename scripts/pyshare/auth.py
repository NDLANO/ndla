#!/usr/bin/env python
# coding:utf-8

import argparse
import sys
from termcolor import cprint

from api_gateway import ApiGateway
from ndla_utils import env_folders, autocomplete
from ssh_utils import NDLASSHTunnel


def _remote_env_folders():
    return filter(lambda x: x != "local", env_folders())


def generate_key(args):
    environment = args.env
    consumer_id = args.consumer_id
    key = args.key

    with NDLASSHTunnel(environment, "api-gateway", "localhost", 8001) as tunnel:
        key = ApiGateway(environment, tunnel).generate_consumer_and_api_key(consumer_id, key)

    cprint("Successfully generated key: {}".format(key))


def main(main_args):
    available_commands = {'generate-key': generate_key}
    available_envs = _remote_env_folders()

    def parse_args(args):
        prog = "ndla auth"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing authentication related tasks",
            epilog="""Examples:
        $ {prog} generate-key <env> <consumer id> <key> # Generate the consumer <consumer id> with the key <key> in the environment <env>.
        $ {prog} generate-key <env> <consumer id># Generate the consumer <consumer id> with a randomly generated key in the environment <env>.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(available_commands.keys()))
        parser.add_argument('env', help='environment')
        parser.add_argument('consumer_id', help='an ID to identify the key')
        parser.add_argument('-k', '--key', help='the key to register. A key will be generated if key is not specified')
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: available_commands.keys(), 2: available_envs}
        print ' '.join(autocomplete(main_args[1:], available_values))
        return

    args = parse_args(main_args[1:])
    chosen_command = available_commands[args.command]
    chosen_command(args)


if __name__ == '__main__':
    main(sys.argv[1:])
