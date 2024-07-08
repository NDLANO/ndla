from argparse import ArgumentParser
from typing import cast
from ..ndla_settings import local_environment
from ..kubectl import Pods
from ..ndla_utils import error_message
from ..command import Command


class Forward(Command):
    def forward(self, env: str, local_port: int) -> None:
        if env == local_environment:
            error_message("Kong admin api is not available in local environment.")
            return

        cli = Pods(env)
        pods = cli.get()
        try:
            pods = [x for x in pods if "konga" in x["name"]]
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

    def start(self) -> None:
        Forward.forward(self, self.args.env, self.args.local_port)

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument(
            "env", help="Specify the environment to forward konga dashboard from"
        )
        parser.add_argument(
            "--local-port",
            help="Specify the local port to forward konga dashboard to",
            default=13338,
        )

    @staticmethod
    def help() -> str:
        return "Forward konga dashboard to local port."
