import os
import subprocess
from typing import Any

from ..ndla_settings import ndla_deploy_path
from ..ndla_utils import cd, info_message


class Locust:
    def __init__(self, settings: dict[Any, Any]):
        self.env: str = settings["env"]

    def start(self) -> None:
        info_message(
            f"Starting locust at localhost:8089 for environment: '{self.env}'..."
        )
        with cd(f"{ndla_deploy_path}/scripts/pyshare/locust"):
            subprocess.call(
                ["locust"], shell=True, env={**os.environ, "NDLA_LOCUST_ENV": self.env}
            )
