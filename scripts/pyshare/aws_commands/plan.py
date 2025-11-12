from argparse import ArgumentParser

from .terraform_base import TerraformCommand


class PlanCommand(TerraformCommand):
    command_name = "plan"

    @staticmethod
    def help() -> str:
        return "Run terraform plan for the given environment"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        TerraformCommand.add_common_arguments(parser)
