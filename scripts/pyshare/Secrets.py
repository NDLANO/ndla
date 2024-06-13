from typing import Generator, cast, Any

from ruamel import yaml
from os import listdir
from os.path import isfile, join, isdir

from .ndla_settings import secrets_path
from .ndla_utils import warning_message


class Secrets:
    def __init__(self) -> None:
        self.secrets_file_names = []
        if not isdir(secrets_path):
            warning_message(
                "Missing secrets folder under {}. No secrets except database credentials will be uploaded"
            )
            return

        for f in listdir(secrets_path):
            if isfile(join(secrets_path, f)) and f.endswith(".secrets.yml"):
                self.secrets_file_names.append(f)

    def get_secrets_for(self, name: str, env: str) -> dict[str, str]:
        with open(join(secrets_path, name), "r") as f:
            return cast(dict[str, str], yaml.safe_load(f).get(env))

    def get_secrets(self) -> Generator[Any, Any, Any]:
        for secrets_file_name in self.secrets_file_names:
            with open(join(secrets_path, secrets_file_name), "r") as f:
                yield secrets_file_name.replace(".secrets.yml", ""), yaml.safe_load(f)
