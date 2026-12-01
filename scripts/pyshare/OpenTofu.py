import json
import subprocess
from typing import Any, cast

from . import tofu_utils
from .ndla_utils import cd
from .ndla_boto3 import AWSClient


class TofuOutput(object):
    _all_cached: dict[Any, Any] | None = None

    def __init__(self, env: str):
        self.env = env

    def __tofu_init(self) -> None:
        with AWSClient(self.env):
            for path in tofu_utils.tofu_env_dirs(self.env):
                tofu_utils.initialize_tofu(path)

    def _all(self) -> dict[Any, Any]:
        if self._all_cached:
            return self._all_cached

        self.__tofu_init()

        output_dict = {}
        with AWSClient(self.env):
            for path in tofu_utils.tofu_env_dirs(self.env):
                with cd(path):
                    out = subprocess.check_output(
                        [
                            "terragrunt",
                            "run",
                            "--tf-forward-stdout",
                            "--",
                            "output",
                            "-json",
                        ]
                    )
                    outputs = {
                        name: output["value"]
                        for name, output in json.loads(out).items()
                    }
                    # Units not applied since infra/roots was removed still have a single "all" output.
                    output_dict.update(outputs.get("all", outputs))

        self._all_cached = output_dict
        return output_dict

    def get(self, variable: str) -> Any:
        return self._all().get(variable)

    def databases(self) -> dict[Any, Any]:
        return cast(dict[Any, Any], self.get("postgres_configs"))
