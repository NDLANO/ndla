import json
import subprocess
from typing import Any, cast

from . import tofu_utils
from .ndla_utils import cd
from .ndla_boto3 import AWSClient

OUTPUT_UNITS = ["aws", "kubernetes"]


class TofuOutput(object):
    _all_cached: dict[Any, Any] | None = None

    def __init__(self, env: str):
        self.env = env

    def _all(self) -> dict[Any, Any]:
        if self._all_cached:
            return self._all_cached

        tofu_utils.generate_stack(self.env)

        with AWSClient(self.env), cd(tofu_utils.tofu_base_dir(self.env)):
            out = subprocess.check_output(
                ["terragrunt", "stack", "output", "--format", "json"]
            )
        unit_outputs = json.loads(out)

        output_dict = {}
        for unit in OUTPUT_UNITS:
            output_dict.update(unit_outputs[unit])

        self._all_cached = output_dict
        return output_dict

    def get(self, variable: str) -> Any:
        return self._all().get(variable)

    def databases(self) -> dict[Any, Any]:
        return cast(dict[Any, Any], self.get("postgres_configs"))
