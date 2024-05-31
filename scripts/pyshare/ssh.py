#!/usr/bin/env python
from argparse import ArgumentParser

from .command import Command
from .ndla_utils import get_selection
from .ndla_utils import settings
from .kubectl import Pods, format_pod_list


class SSH(Command):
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
        print("Use ctrl-d (or `exit`) to terminate shell...")
        cli.exec(pods[selection].get("name", ""), command="sh")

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
        return "SSH into an instance in a specified environment"
