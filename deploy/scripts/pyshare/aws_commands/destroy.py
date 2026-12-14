from argparse import ArgumentParser

from .tofu_base import TofuCommand


class DestroyCommand(TofuCommand):
    command_name = "destroy"

    @staticmethod
    def help() -> str:
        return "Run tofu destroy for the given environment"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        TofuCommand.add_common_arguments(parser)
