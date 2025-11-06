from argparse import ArgumentParser

from ..command import Command

from .common import call_terraform_on_env


class TerraformCommand(Command):
    command_name: str = ""

    def start(self) -> None:  # pragma: no cover - CLI integration
        call_terraform_on_env(
            self.command_name,
            self.args.env,
            getattr(self.args, "skip_terraform", False),
            getattr(self.args, "only_terraform", False),
            getattr(self.args, "tfvar", []),
        )

    @staticmethod
    def help() -> str:
        return "Run terraform command"

    @staticmethod
    def add_common_arguments(
        parser: ArgumentParser, *, include_execution_flags: bool = False
    ) -> None:
        parser.add_argument(
            "-e",
            "--tfvar",
            action="append",
            help="Pass some variable to terraform.",
            nargs="?",
        )

        if include_execution_flags:
            parser.add_argument(
                "--skip-terraform",
                "-s",
                help="Skip terraform execution for {prog} apply <env>.\n"
                "Useful for debugging commands ran after terraform apply.".format(
                    prog=parser.prog
                ),
                action="store_true",
            )
            parser.add_argument(
                "--only-terraform",
                "-t",
                help="Execute only terraform.\n"
                "Useful for terraform applying without waiting for other operations.",
                action="store_true",
            )
