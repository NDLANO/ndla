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
        self.terraform_dir = os.path.join(
            ndla_deploy_path,
            "config",
            "terraform",
            "kubernetes",
            "local",
            "kubernetes",
        )

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Run terraform apply for the local k3d environment."
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument(
            "--init",
            action="store_true",
            help="Run terraform init before executing terraform apply.",
        )
        parser.add_argument(
            "terraform_args",
            nargs=argparse.REMAINDER,
            help="Additional arguments forwarded to terraform apply.",
        )

    @staticmethod
    def help() -> str:
        return "Run terraform apply for the local k3d environment."

    def run_terraform(self, args: list[str]) -> None:
        info_message(f"Running '{' '.join(args)}' in {self.terraform_dir}", bold=True)
        subprocess.run(args, check=True, cwd=self.terraform_dir)

    def start(self) -> None:
        if not os.path.isdir(self.terraform_dir):
            fail_with_message(
                f"Terraform directory '{self.terraform_dir}' does not exist. "
                "Make sure the repository is in sync."
            )

        terraform_args = self.args.terraform_args or []
        if terraform_args and terraform_args[0] == "--":
            terraform_args = terraform_args[1:]

        if self.args.init:
            self.run_terraform(["terraform", "init"])

        apply_command = ["terraform", "apply", "-auto-approve", *terraform_args]
        self.run_terraform(apply_command)
