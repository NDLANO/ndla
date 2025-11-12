from argparse import ArgumentParser

from .terraform_base import TerraformCommand


class DestroyCommand(TerraformCommand):
    command_name = "destroy"

    @staticmethod
    def help() -> str:
        return "Run terraform destroy for the given environment"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        TerraformCommand.add_common_arguments(parser)
