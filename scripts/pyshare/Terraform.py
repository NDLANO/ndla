import json
import subprocess
import os

from . import terraform_utils
from .ndla_utils import cd, warning_message
from .ndla_boto3 import AWSClient
from typing import Optional, Dict, Any


class TerraformOutput(object):
    env: Optional[str] = None
    _all_cached = None

    def __init__(self, env: str):
        self.env = env

    def __terraform_init(self):
        with AWSClient(self.env):
            for path in terraform_utils.terraform_env_dirs(self.env):
                terraform_utils.initialize_terraform(path)

    def _all(self):
        if self._all_cached:
            return self._all_cached

        self.__terraform_init()

        output_dict = {}
        with AWSClient(self.env):
            for path in terraform_utils.terraform_env_dirs(self.env):
                with cd(path):
                    out = subprocess.check_output("terraform output -json", shell=True)
                    outputs = json.loads(out)
                    for output_name, output_body in outputs.items():
                        output_dict[output_name] = output_body.get('value')

        self._all_cached = output_dict
        return output_dict

    def get(self, variable: str):
        return self._all().get(variable)

    def databases(self):
        return self.get("postgres_configs")

    def grafana(self):
        return {key: value for key, value in list(self._all().items()) if "grafana_access" in key and len(value) > 0}
