from argparse import ArgumentParser

from .tofu_base import TofuCommand


class ApplyCommand(TofuCommand):
    command_name = "apply"

    @staticmethod
    def help() -> str:
        return "Run tofu apply for the given environment"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument(
            "components",
            default=["all"],
            nargs="*",
            help="List of one or more components which haven't been been deployed before in this "
            "environment and thus should have an initial deployment. Default is deploy of all components. Use --no-deploy to omit deployment.",
        )
        parser.add_argument(
            "-n",
            "--no-deploy",
            help="Don't deploy new components in environment",
            action="store_true",
        )
        parser.add_argument(
            "--auto-approve",
            help="Apply each unit without asking for approval.",
            action="store_true",
        )
        TofuCommand.add_common_arguments(parser, include_execution_flags=True)
