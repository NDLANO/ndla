import argparse
import os
import subprocess

from ...command import Command
from ...ndla_settings import ndla_deploy_path
from ...ndla_utils import fail_with_message, info_message


class Apply(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.cluster_name = "ndlalocal"
        self.tofu_dir = os.path.join(
            ndla_deploy_path,
            "infra",
            "live",
            "local",
            "kubernetes",
        )

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Run tofu apply for the local k3d environment."
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument(
            "--init",
            action="store_true",
            help="Run tofu init before executing tofu apply.",
        )
        parser.add_argument(
            "tofu_args",
            nargs=argparse.REMAINDER,
            help="Additional arguments forwarded to tofu apply.",
        )

    @staticmethod
    def help() -> str:
        return "Run tofu apply for the local k3d environment."

    def run_tofu(self, args: list[str]) -> None:
        info_message(f"Running '{' '.join(args)}' in {self.tofu_dir}", bold=True)
        subprocess.run(args, check=True, cwd=self.tofu_dir)

    def start(self) -> None:
        if not os.path.isdir(self.tofu_dir):
            fail_with_message(
                f"OpenTofu directory '{self.tofu_dir}' does not exist. "
                "Make sure the repository is in sync."
            )

        tofu_args: list[str] = self.args.tofu_args or []
        if tofu_args and tofu_args[0] == "--":
            tofu_args = tofu_args[1:]

        if self.args.init:
            self.run_tofu(["tofu", "init"])

        apply_command = ["tofu", "apply", "-auto-approve", *tofu_args]
        self.run_tofu(apply_command)
