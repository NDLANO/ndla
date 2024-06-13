import os
from argparse import Namespace, ArgumentParser
from typing import cast

import ruamel.yaml as yaml
import random
import string

from ..command import Command
from ..ndla_settings import ndla_deploy_path
from ..Blackbox.Blackbox import BlackboxEditFile
from ..ndla_utils import info_message, milestone_message
from ..gateway.model.api_gateway_config_models import kong_config_from_config_file


class GenerateSecrets(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)
        self.args = args
        self.env: list[str] = self.args.env
        self.secret_file = "environment_secrets.yml"

    def _read_secret(self, filepath: str) -> dict[str, dict[str, str]] | None:
        prints_dir = self.get_path()
        file_path = os.path.join(prints_dir, filepath)
        try:
            with open(file_path, "r") as file:
                data = yaml.safe_load(file)
            return cast(dict[str, dict[str, str]], data)
        except Exception as e:
            print(f"Failed to read config file: {e}")
            return None

    def get_path(self) -> str:
        return os.path.join(ndla_deploy_path, self.rel_path())

    def rel_path(self) -> str:
        return os.path.join("scripts", "pyshare", "Kong")

    def _generate_secret(self, length: int = 32) -> str:
        return "".join(random.choices(string.ascii_letters + string.digits, k=length))

    def _create_environment_secrets(self) -> dict[str, dict[str, str]]:
        if "all" in self.env:
            environments: list[str] = ["test", "staging", "prod"]
        else:
            environments = self.env
        env_secrets = self._read_secret(self.secret_file) or {}

        for env in environments:
            consumers = kong_config_from_config_file().consumers.getenv(env).clients
            env_secrets[env] = {
                consumer: self._generate_secret() for consumer in consumers
            }
        return env_secrets

    def _save_to_yaml(self, data: dict[str, dict[str, str]]) -> None:
        secret_file = os.path.join(self.rel_path(), self.secret_file)
        with BlackboxEditFile(secret_file, "w") as file:
            yaml.dump(data, file, default_flow_style=False)

    def start(self) -> None:
        info_message(
            f"Creating secrets for environments: {self.env if self.env is not None else 'all'}"
        )
        secrets = self._create_environment_secrets()
        milestone_message("Secrets created successfully")
        self._save_to_yaml(secrets)

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument(
            "env", help="Specify the environment to generate config for", nargs="+"
        )

    @staticmethod
    def help() -> str:
        return "Generate configuration files for specified environments"
