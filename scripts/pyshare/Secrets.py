import yaml
from os import listdir
from os.path import isfile, join, isdir

from .ndla_settings import secrets_path


class Secrets:
    def __init__(self):
        self.secrets_file_names = []
        if isdir(secrets_path):
            for f in listdir(secrets_path):
                if isfile(join(secrets_path, f)) and f.endswith(".secrets.yml"):
                    self.secrets_file_names.append(f)

    def get_secrets(self):
        for secrets_file_name in self.secrets_file_names:
            with open(join(secrets_path, secrets_file_name), "r") as f:
                yield secrets_file_name.replace(".secrets.yml", ""), yaml.load(f)
