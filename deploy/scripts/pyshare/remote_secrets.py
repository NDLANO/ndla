import argparse

from .command import Command
from .ndla_utils import milestone_message
from .kubectl import Secrets, ConfigMaps


def _list_secrets(env: str, skip_secrets: bool, skip_configmaps: bool) -> None:
    if not skip_secrets:
        milestone_message("Secrets:")
        secret_cli = Secrets(env)
        for secret_name in secret_cli.list():
            print(secret_name)

    if not skip_configmaps:
        milestone_message("ConfigMaps:")
        config_cli = ConfigMaps(env)
        for cm_name in config_cli.list():
            print(cm_name)


def _get_secrets(
    env: str, regex: str, skip_secrets: bool, skip_configmaps: bool
) -> None:
    if not skip_secrets:
        secret_cli = Secrets(env)
        for x in secret_cli.get_multiple(regex):
            print(f"{x['name']}:")
            for secret_key, secret_value in x["data"].items():
                print(f"\t{secret_key}={secret_value}")
    if not skip_configmaps:
        config_cli = ConfigMaps(env)
        for x in config_cli.get_multiple(regex):
            print(f"{x['name']}:")
            for cm_key, cm_value in x["data"].items():
                print(f"\t{cm_key}={cm_value}")


class RemoteSecrets(Command):
    def start(self) -> None:
        if self.args.list:
            _list_secrets(
                self.args.environment, self.args.skip_secrets, self.args.skip_configmap
            )
        else:
            _get_secrets(
                self.args.environment,
                self.args.regex,
                self.args.skip_secrets,
                self.args.skip_configmap,
            )

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Get secrets for a component"
        parser.epilog = """Example:
        $ {prog} <environment> <component> # Get secrets for a component in an environment
        """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument("environment", help="Environment for the component")
        parser.add_argument("--regex", "-r", help="Regex of secrets to display")
        parser.add_argument(
            "--skip-configmap",
            "-s",
            action="store_true",
            help="Skip configmaps (Useful for listing only secrets)",
        )
        parser.add_argument(
            "--skip-secrets",
            "-c",
            action="store_true",
            help="Skip secrets (Useful for listing only configmaps)",
        )
        parser.add_argument(
            "--list", "-l", action="store_true", help="List all components with secrets"
        )

    @staticmethod
    def help() -> str:
        return "Get secrets for a component"
