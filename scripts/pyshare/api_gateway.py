import sys
import argparse

from . import ndla_settings as settings
from .ndla_utils import milestone_message, error_message, env_folders, autocomplete, check_deploy_branch
from .ssh_utils import NDLASSHTunnel
from .Terraform import TerraformOutput
from .gateway import Consumers, Routing, ApiGateway
from .kubectl import Pods


class Mocktunnel:
    def __init__(self):
        self.local_bind_address = "localhost"
        self.local_bind_port = 8001


def routing(args):
    def new_routing(args):
        env_name = args.env
        milestone_message("Setting up routing for environment {}".format(env_name))

        if env_name == settings.local_environment:
            Routing(args.env, ApiGateway(args.env, Mocktunnel())).setup_routing()
        else:
            try:
                with Pods.PortForward(env_name, "api-gateway", 8001) as tunnel:
                    Routing(env_name, ApiGateway(env_name, tunnel)).setup_routing()
            except:
                error_message(
                    'Could not set up api-gateway correctly. This means the env will not work properly. Aborting...')
                raise

    def old_routing(args):
        env_name = args.env
        milestone_message("Setting up routing for environment {}".format(env_name))

        if env_name == settings.local_environment:
            Routing(args.env, ApiGateway(args.env, Mocktunnel())).setup_routing()
        else:
            endpoints = TerraformOutput(env_name).endpoints()
            try:
                with NDLASSHTunnel(env_name, "api-gateway", "localhost", 8001) as tunnel:
                    Routing(env_name, ApiGateway(env_name, tunnel), endpoints).setup_routing()
            except:
                error_message(
                    'Could not set up api-gateway correctly. This means the env will not work properly. Aborting...')
                raise

    if settings.env_is_k8s_enabled(args.env):
        return new_routing(args)
    else:
        return old_routing(args)


def consumers(args):
    def new_consumers(args):
        env_name = args.env
        milestone_message("Setting up consumers for environment {}".format(env_name))

        if env_name == settings.local_environment:
            consumers = Consumers(env_name, ApiGateway(args.env, Mocktunnel()))
            consumers.setup_consumers()
            consumers.setup_anonymous_access()
        else:
            try:
                with Pods.PortForward(env_name, "api-gateway", 8001) as tunnel:
                    consumers = Consumers(env_name, ApiGateway(env_name, tunnel))
                    consumers.setup_consumers()
                    consumers.setup_anonymous_access()
            except:
                error_message(
                    'Could not set up api-gateway consumers correctly. This means the env will not work properly. Aborting...')
                raise

    def old_consumers(args):
        env_name = args.env
        milestone_message("Setting up consumers for environment {}".format(env_name))

        if env_name == settings.local_environment:
            consumers = Consumers(env_name, ApiGateway(args.env, Mocktunnel()))
            consumers.setup_consumers()
            consumers.setup_anonymous_access()
        else:
            try:
                with NDLASSHTunnel(env_name, "api-gateway", "localhost", 8001) as tunnel:
                    consumers = Consumers(env_name, ApiGateway(env_name, tunnel))
                    consumers.setup_consumers()
                    consumers.setup_anonymous_access()
            except:
                error_message(
                    'Could not set up api-gateway consumers correctly. This means the env will not work properly. Aborting...')
                raise

    if settings.env_is_k8s_enabled(args.env):
        return new_consumers(args)
    else:
        return old_consumers(args)


def configure(args):
    milestone_message("Configure api-gateway")
    consumers(args)
    routing(args)


def print_config(args):
    def new_print_config(args):
        env_name = args.env
        milestone_message("Printing current config for environment {}".format(env_name))
        if env_name == settings.local_environment:
            Consumers(env_name, ApiGateway(args.env, Mocktunnel())).print_consumers(args.pretty)
            Routing(args.env, ApiGateway(args.env, Mocktunnel())).print_routing(args.pretty)
        else:
            try:
                with Pods.PortForward(env_name, "api-gateway", 8001) as tunnel:
                    Consumers(env_name, ApiGateway(env_name, tunnel)).print_consumers(args.pretty)
                    Routing(env_name, ApiGateway(env_name, tunnel)).print_routing(args.pretty)
            except:
                error_message('Could not print info from api-gateway correctly. Aborting...')
                raise

    def old_print_config(args):
        env_name = args.env
        milestone_message("Printing current config for environment {}".format(env_name))
        if env_name == settings.local_environment:
            Consumers(env_name, ApiGateway(args.env, Mocktunnel())).print_consumers(args.pretty)
            Routing(args.env, ApiGateway(args.env, Mocktunnel())).print_routing(args.pretty)
        else:
            endpoints = TerraformOutput(env_name).endpoints()
            try:
                with NDLASSHTunnel(env_name, "api-gateway", "localhost", 8001) as tunnel:
                    Consumers(env_name, ApiGateway(env_name, tunnel)).print_consumers(args.pretty)
                    Routing(env_name, ApiGateway(env_name, tunnel), endpoints).print_routing(args.pretty)
            except:
                error_message('Could not print info from api-gateway correctly. Aborting...')
                raise

    if settings.env_is_k8s_enabled(args.env):
        return new_print_config(args)
    else:
        return old_print_config(args)


def migrate(args):
    def new_migrate(args):
        env_name = args.env
        if env_name == settings.local_environment:
            ApiGateway(args.env, Mocktunnel()).migrate(env_name, args.init, args.finish)
        else:
            try:
                with Pods.PortForward(env_name, "api-gateway", 8001) as tunnel:
                    ApiGateway(env_name, tunnel).migrate(env_name, args.init, args.finish)
            except:
                error_message('Could not migrate api-gateway correctly. Aborting...')
                raise

    def old_migrate(args):
        env_name = args.env
        if env_name == settings.local_environment:
            ApiGateway(args.env, Mocktunnel()).migrate(env_name, args.init, args.finish)
        else:
            try:
                with NDLASSHTunnel(env_name, "api-gateway", "localhost", 8001) as tunnel:
                    ApiGateway(env_name, tunnel).migrate(env_name, args.force, args.finish)
            except:
                error_message('Could not migrate api-gateway correctly. Aborting...')
                raise

    if settings.env_is_k8s_enabled(args.env):
        return new_migrate(args)
    else:
        return old_migrate(args)


def main(main_args):
    available_commands = {'routing': routing,
                          'consumers': consumers,
                          'print_config': print_config,
                          'configure': configure,
                          'migrate': migrate}
    available_envs = env_folders()

    def parse_args(args):
        prog = "ndla gateway"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing api-gateway related tasks",
            epilog="""Examples:
        $ {prog} routing <env> # Setup routing in the environment <env>.
        $ {prog} print_config <env> # Print current config in the environment <env>.
        $ {prog} migrate <env> # Migrates kong database to the version specified in api-gateway-config.yml.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(list(available_commands.keys())))
        parser.add_argument('env', help='environment')
        parser.add_argument("-p", "--pretty", action="store_true", help="Pretty print json")
        parser.add_argument("-i", "--init", action="store_true", help="Initializes the datastore for running the current version. Used before deploying the gateway for the first time.")
        parser.add_argument("-f", "--finish", action="store_true", help="Signifies that the migration is complete. Prevents old cluster from creating new nodes. Should be ran after migration.")
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: list(available_commands.keys()), 2: available_envs}
        print(' '.join(autocomplete(main_args[1:], available_values)))
        return
    else:
        check_deploy_branch()

    args = parse_args(main_args[1:])
    chosen_command = available_commands[args.command]
    chosen_command(args)


if __name__ == '__main__':
    main(sys.argv[1:])
