import os
import subprocess

from . import ndla_settings as settings
from . import ndla_utils


def tofu_base_dir(env: str) -> str:
    return os.path.join(settings.tofu_dir, env)


def tofu_env_dir(env: str, state: str) -> str:
    return os.path.join(tofu_base_dir(env), state)


def tofu_env_dirs(env: str) -> list[str]:
    base_path = tofu_base_dir(env)
    return [os.path.join(base_path, "main"), os.path.join(base_path, "kubernetes")]


tofu_initalized: dict[str, bool] = {}


def initialize_tofu(path: str) -> None:
    """Helper to only do OpenTofu initialization once."""
    print(f"Initializing state for {path}")
    if not tofu_initalized.get(path, False):
        with ndla_utils.cd(path):
            c = subprocess.call("tofu init", shell=True)
            if c == 0:
                tofu_initalized[path] = True
