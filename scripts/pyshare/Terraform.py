import json
import subprocess
from typing import Any, cast

from . import terraform_utils
from .ndla_utils import cd
from .ndla_boto3 import AWSClient


class TerraformOutput(object):
    _all_cached = None

    def __init__(self, env: str):
        self.env = env

    def __terraform_init(self) -> None:
        with AWSClient(self.env):
            for path in terraform_utils.terraform_env_dirs(self.env):
                terraform_utils.initialize_terraform(path)

    def _all(self) -> dict[Any, Any]:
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
                        output_dict[output_name] = output_body.get("value")

        self._all_cached = output_dict
        return output_dict

    def get(self, variable: str) -> Any:
        return self._all().get(variable)

    def databases(self) -> dict[Any, Any]:
        return cast(dict[Any, Any], self.get("postgres_configs"))
