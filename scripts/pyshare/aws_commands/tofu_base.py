from argparse import ArgumentParser

from ..command import Command

from .common import call_tofu_on_env


class TofuCommand(Command):
    command_name: str = ""

    def start(self) -> None:
        call_tofu_on_env(
            self.command_name,
            self.args.env,
            getattr(self.args, "skip_tofu", False),
            getattr(self.args, "only_tofu", False),
            getattr(self.args, "tfvar", []),
            getattr(self.args, "units", None),
            getattr(self.args, "auto_approve", False),
        )

    @staticmethod
    def help() -> str:
        return "Run OpenTofu command"

    @staticmethod
    def add_unit_argument(parser: ArgumentParser) -> None:
        parser.add_argument(
            "-u",
            "--unit",
            action="append",
            dest="units",
            metavar="UNIT",
            help="Only run the given Terragrunt unit. Can be given multiple times.\n"
            "Defaults to every unit in the environment.",
        )

    @staticmethod
    def add_common_arguments(
        parser: ArgumentParser, *, include_execution_flags: bool = False
    ) -> None:
        TofuCommand.add_unit_argument(parser)
        parser.add_argument(
            "-e",
            "--tfvar",
            action="append",
            help="Pass some variable to OpenTofu.",
            nargs="?",
        )

        if include_execution_flags:
            parser.add_argument(
                "--skip-tofu",
                "-s",
                help="Skip OpenTofu execution for {prog} apply <env>.\n"
                "Useful for debugging commands ran after tofu apply.".format(
                    prog=parser.prog
                ),
                action="store_true",
            )
            parser.add_argument(
                "--only-tofu",
                "-t",
                help="Execute only OpenTofu.\n"
                "Useful for tofu applying without waiting for other operations.",
                action="store_true",
            )
