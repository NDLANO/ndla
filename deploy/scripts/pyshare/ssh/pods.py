import argparse
from argparse import Namespace

from .. import ndla_settings
from ..command import Command
from ..kubectl import Pods, format_pod_list
from ..ndla_utils import get_selection


class SSHPods(Command):
    @staticmethod
    def help() -> str:
        return "Opens a shell to a pod in the specified environment"

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.env: str = self.args.environment
        self.service_name = self.args.service_name

    def start(self) -> None:
        if self.args.environment == ndla_settings.local_environment:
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
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = SSHPods.help()
        parser.add_argument("environment", help="the target environment")
        parser.add_argument("-s", "--service-name", help="which service to ssh into")
