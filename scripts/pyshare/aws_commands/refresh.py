from argparse import ArgumentParser

from .terraform_base import TerraformCommand


class RefreshCommand(TerraformCommand):
    command_name = "refresh"

    @staticmethod
    def help() -> str:
        return "Run terraform refresh for the given environment"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        TerraformCommand.add_common_arguments(parser)
