import json
import subprocess
import os

from . import ndla_settings as settings
from .ndla_utils import cd, warning_message
from .ndla_boto3 import AWSClient
from typing import Optional, Dict, Any


class TerraformOutput(object):
    env: Optional[str] = None
    _all_cached = None

    def __init__(self, env: str):
        self.env = env

    def __terraform_init(self):
        with cd(settings.terraform_env_dir(self.env)):
            with AWSClient(self.env):
                subprocess.call("terraform init", shell=True)

    def _all(self):
        if self._all_cached:
            return self._all_cached

        self.__terraform_init()

        output_dict = {}
        with cd(settings.terraform_env_dir(self.env)):
            with AWSClient(self.env):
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

    def elasticsearch_endpoints(self):
        outputs = self._all()
        return {
            "region": outputs.get("aws_region", "eu-central-1"),
            "endpoints": outputs.get("elasticsearch_hostnames")
        }

    def endpoints(self):
        warning_message(
            "Since kubernetes setup requires no infrastructure setup for standalone components, endpoints should be generated from services rather than terraform.")
        return {}

    def grafana(self):
        return {key: value for key, value in list(self._all().items()) if "grafana_access" in key and len(value) > 0}

    def is_root_module(self, module):
        path = module["path"]
        return len(path) <= 3

    @staticmethod
    def outputs_from_module(x):
        return x["outputs"]
