from argparse import ArgumentParser

from .tofu_base import TofuCommand


class RefreshCommand(TofuCommand):
    command_name = "refresh"

    @staticmethod
    def help() -> str:
        return "Run tofu refresh for the given environment"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        TofuCommand.add_common_arguments(parser)
