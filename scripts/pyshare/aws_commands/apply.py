from argparse import ArgumentParser

from .terraform_base import TerraformCommand


class ApplyCommand(TerraformCommand):
    command_name = "apply"

    @staticmethod
    def help() -> str:
        return "Run terraform apply for the given environment"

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
        TerraformCommand.add_common_arguments(parser, include_execution_flags=True)
