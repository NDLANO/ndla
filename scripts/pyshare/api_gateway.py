import sys
import argparse

import ndla_settings as settings
from ndla_utils import milestone_message, error_message, env_folders, autocomplete, environment_state_path, check_deploy_branch
from ndla_boto3 import AWSClient
from ssh_utils import NDLASSHTunnel
from Terraform import TerraformOutput
from gateway.Consumers import Consumers
from gateway.Routing import Routing
from gateway.ApiGateway import ApiGateway


class Mocktunnel:
    def __init__(self):
        self.local_bind_address = "localhost"
        self.local_bind_port = 8001


def configure(env_name, force_recreate, verbose):
    milestone_message("Configuring api-gateway for environment {}".format(env_name))
    consumers(env_name, force_recreate, verbose)
    routing(env_name, force_recreate, verbose)


def routing(env_name, force_recreate, verbose):
    milestone_message("Setting up routing for environment {}".format(env_name))

    if env_name == settings.local_environment:
        Routing(env_name, ApiGateway(env_name, Mocktunnel()), force_recreate=force_recreate, verbose=verbose).setup_routing()
    else:
        AWSClient().login(env_name)
        endpoints = TerraformOutput(env_name).endpoints()
        try:
            with NDLASSHTunnel(env_name, "api-gateway", "localhost", 8001) as tunnel:
                Routing(env_name, ApiGateway(env_name, tunnel), force_recreate=force_recreate, verbose=verbose, endpoints=endpoints).setup_routing()
        except:
            error_message('Could not set up api-gateway correctly. This means the env will not work properly. Aborting...')
            raise


def consumers(env_name, force_recreate, verbose):
    milestone_message("Setting up consumers for environment {}".format(env_name))

    if env_name == settings.local_environment:
        Consumers(ApiGateway(env_name, Mocktunnel()), force_recreate=force_recreate, verbose=verbose).setup_consumers()
    else:
        try:
            with NDLASSHTunnel(env_name, "api-gateway", "localhost", 8001) as tunnel:
                Consumers(ApiGateway(env_name, tunnel), force_recreate=force_recreate, verbose=verbose).setup_consumers()
        except:
            error_message('Could not set up api-gateway consumers correctly. This means the env will not work properly. Aborting...')
            raise


def print_config(env_name, force_recreate, verbose):
    milestone_message("Printing current config for environment {}".format(env_name))
    if env_name == settings.local_environment:
        Consumers(ApiGateway(args.env, Mocktunnel())).print_consumers(verbose)
        Routing(args.env, ApiGateway(args.env, Mocktunnel())).print_routing(verbose)
    else:
        endpoints = TerraformOutput(env_name).endpoints()
        try:
            with NDLASSHTunnel(env_name, "api-gateway", "localhost", 8001) as tunnel:
                Consumers(ApiGateway(env_name, tunnel), force_recreate=force_recreate, verbose=verbose).print_consumers(verbose)
                Routing(env_name, ApiGateway(env_name, tunnel), force_recreate=force_recreate, verbose=verbose, endpoints=endpoints).print_routing(verbose)
        except:
            error_message('Could not print info from api-gateway correctly. Aborting...')
            raise


def main(main_args):
    available_commands = {'routing': routing, 'consumers': consumers, 'configure': configure, 'print': print_config}
    available_envs = env_folders()

    def parse_args(args):
        prog = "ndla gateway"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing api-gateway related tasks",
            epilog="""Examples:
        $ {prog} routing <env> # Setup routing in the environment <env>.
        $ {prog} consumers <env> # Setup consumers in the environment <env>.
        $ {prog} configure <env> # Shortcut for consumers + routing
        $ {prog} print <env> # Print configuration to standard out for environment <env>.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(available_commands.keys()))
        parser.add_argument('env', help='environment')
        parser.add_argument('-f', '--force-recreate', action="store_true", help='Force recreation')
        parser.add_argument("-v", "--verbose", action="store_true", help="Print extra debug info")
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: available_commands.keys(), 2: available_envs}
        print ' '.join(autocomplete(main_args[1:], available_values))
        return

    else:
        check_deploy_branch()

    args = parse_args(main_args[1:])
    chosen_command = available_commands[args.command]
    chosen_command(args.env, args.force_recreate, args.verbose)


if __name__ == '__main__':
    main(sys.argv[1:])
