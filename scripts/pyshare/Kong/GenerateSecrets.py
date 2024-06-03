import os
from argparse import Namespace

import ruamel.yaml as yaml
import random
import string

from ..command import Command
from .. import ndla_settings as settings
from ..ndla_utils import info_message, milestone_message
from ..gateway.model.api_gateway_config_models import kong_config_from_config_file


class GenerateSecrets(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)
        self.args = args
        self.env: list[str] | str | None = [self.args.env] if self.args.env else None
        self.secret_file = "environment_secrets.yml"

    def _read_secret(self, filepath):
        prints_dir = self.get_path()
        file_path = os.path.join(prints_dir, filepath)
        try:
            with open(file_path, "r") as file:
                data = yaml.safe_load(file)
            return data
        except Exception as e:
            print(f"Failed to read config file: {e}")
            return None

    def get_path(self):
        return os.path.join(settings.ndla_deploy_path, "scripts", "pyshare", "Kong")

    def _generate_secret(self, length=32):
        return "".join(random.choices(string.ascii_letters + string.digits, k=length))

    def _create_environment_secrets(self):
        if self.env == "all":
            environments: list[str] = ["test", "staging", "prod"]
        else:
            environments = self.env  # type: ignore
        env_secrets = self._read_secret(self.secret_file)

        for env in environments:
            consumers = kong_config_from_config_file().consumers.getenv(env).clients
            env_secrets[env] = {
                consumer: self._generate_secret() for consumer in consumers
            }
        return env_secrets

    def _save_to_yaml(self, data):
        prints_dir = self.get_path()
        file_path = os.path.join(prints_dir, self.secret_file)
        with open(file_path, "w") as file:
            yaml.dump(data, file, default_flow_style=False)

    def start(self):
        info_message(
            f"Creating secrets for environments: {self.env if self.env is not None else 'all'}"
        )
        secrets = self._create_environment_secrets()
        self._save_to_yaml(secrets)
        milestone_message("Secrets created successfully")

    @staticmethod
    def add_args(parser):
        parser.add_argument(
            "env", help="Specify the environment to generate config for"
        )

    @staticmethod
    def help():
        return "Generate configuration files for specified environments"
