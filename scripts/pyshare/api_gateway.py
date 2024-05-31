import argparse
from typing import cast

from .command import Command
from . import ndla_settings as settings
from .ndla_utils import milestone_message, error_message
from .gateway.ApiGateway import ApiGateway
from .gateway.Routing import Routing
from .gateway.Consumers import Consumers

from .kubectl import Pods


class Mocktunnel:
    def __init__(self) -> None:
        self.local_bind_address = "localhost"
        self.local_bind_port = 8001


def routing(args: argparse.Namespace) -> None:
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
                "Could not set up api-gateway correctly. This means the env will not work properly. Aborting..."
            )
            raise


def consumers(args: argparse.Namespace) -> None:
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
                "Could not set up api-gateway consumers correctly. This means the env will not work properly. Aborting..."
            )
            raise


def configure(args: argparse.Namespace) -> None:
    milestone_message("Configure api-gateway")
    consumers(args)
    routing(args)


def print_config(args: argparse.Namespace) -> None:
    env_name = args.env
    milestone_message("Printing current config for environment {}".format(env_name))
    if env_name == settings.local_environment:
        Consumers(env_name, ApiGateway(args.env, Mocktunnel())).print_consumers(
            args.pretty
        )
        Routing(args.env, ApiGateway(args.env, Mocktunnel())).print_routing(args.pretty)
    else:
        try:
            with Pods.PortForward(env_name, "api-gateway", 8001) as tunnel:
                Consumers(env_name, ApiGateway(env_name, tunnel)).print_consumers(
                    args.pretty
                )
                Routing(env_name, ApiGateway(env_name, tunnel)).print_routing(
                    args.pretty
                )
        except:
            error_message(
                "Could not print info from api-gateway correctly. Aborting..."
            )
            raise


def migrate(args: argparse.Namespace) -> None:
    env_name = args.env
    if env_name == settings.local_environment:
        ApiGateway(args.env, Mocktunnel()).migrate(
            env_name, args.init, args.finish, args.new_version
        )
    else:
        try:
            with Pods.PortForward(env_name, "api-gateway", 8001) as tunnel:
                ApiGateway(env_name, tunnel).migrate(
                    env_name, args.init, args.finish, args.new_version
                )
        except:
            error_message("Could not migrate api-gateway correctly. Aborting...")
            raise


def kong(args: argparse.Namespace) -> None:
    env_name = args.env
    if env_name == settings.local_environment:
        error_message("Kong admin api is not available in local environment.")
        return

    cli = Pods(env_name)
    pods = cli.get()
    try:
        pods = [x for x in pods if "konga" in x["name"]]
        local_port = 13338
        tunnel_process = cli.port_forward(
            local_port, cast(str, pods[0].get("name")), 1337
        )
        print(
            "Open browser at address http://{}:{}/#!/connections to view konga dashboard.".format(
                "localhost", local_port
            )
        )
        print("Use ctrl-c to disconnect tunnel.")
        try:
            tunnel_process.wait()
        except KeyboardInterrupt:
            print("Closed tunnel...")
    except:
        error_message("Could not connect to kong admin api. Aborting...")
        raise


class Gateway(Command):
    available_commands = {
        "routing": routing,
        "consumers": consumers,
        "print_config": print_config,
        "configure": configure,
        "migrate": migrate,
        "kong": kong,
    }

    def start(self) -> None:
        chosen_command = self.available_commands[self.args.subcommand]
        chosen_command(self.args)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Script performing api-gateway related tasks"
        parser.epilog = """Examples:
        $ {prog} routing <env> # Setup routing in the environment <env>.
        $ {prog} print_config <env> # Print current config in the environment <env>.
        $ {prog} migrate <env> # Migrates kong database to the version specified in api-gateway-config.yml.
        """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawDescriptionHelpFormatter

        parser.add_argument(
            "subcommand", help="|".join(list(Gateway.available_commands.keys()))
        )
        parser.add_argument("env", help="environment")
        parser.add_argument(
            "-p", "--pretty", action="store_true", help="Pretty print json"
        )
        parser.add_argument(
            "-i",
            "--init",
            action="store_true",
            help="Initializes the datastore for running the current version. Used before deploying the gateway for the first time.",
        )
        parser.add_argument(
            "-f",
            "--finish",
            action="store_true",
            help="Signifies that the migration is complete. Prevents old cluster from creating new nodes. Should be ran after migration.",
        )
        parser.add_argument(
            "-n",
            "--new-version",
            help="Override version set in {}. May only be used with migrate command.".format(
                settings.kong_config_file
            ),
        )

    @staticmethod
    def help() -> str:
        return "Perform api-gateway related tasks"
