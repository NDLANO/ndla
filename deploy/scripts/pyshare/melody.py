#!/usr/bin/env python

import random
from argparse import ArgumentParser

from . import ndla_settings as settings
from .command import Command
from .kubectl import Pods, format_pod_list
from .ndla_utils import get_selection


class Melody(Command):
    def start(self) -> None:
        if self.args.environment == settings.local_environment:
            print("Only for remote servers. Use docker ps to get local servers.")
            return

        cli = Pods(self.args.environment)
        pods = cli.get()

        # Only display relevant services (if service_name is set)
        if self.args.service_name:
            pods = [x for x in pods if self.args.service_name in x["name"]]
        print(format_pod_list(pods))

        selection = get_selection("Select pod", 0, len(pods) - 1)

        print("Selected", pods[selection].get("name"))

        local_port = random.randint(20000, 40000)
        remote_port = 5000 if "taxonomy" in self.args.service_name else 80

        tunnel_process = cli.port_forward(
            local_port, pods[selection].get("name", ""), remote_port
        )
        print(
            "Open browser at address http://{}:{}/monitoring to view javamelody data.".format(
                "localhost", local_port
            )
        )
        print("Use ctrl-c to disconnect tunnel.")
        try:
            tunnel_process.wait()
        except KeyboardInterrupt:
            print("Closed tunnel...")

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="the target environment")
        parser.add_argument("-s", "--service-name", help="which service to ssh into")
        parser.add_argument(
            "-f",
            "--force-update",
            help="force update the cached server list",
            action="store_true",
        )

    @staticmethod
    def help() -> str:
        return "show javamelody information for an instance in a specified environment"
