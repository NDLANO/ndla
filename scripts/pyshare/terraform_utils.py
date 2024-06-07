import os
import subprocess

from . import ndla_settings as settings
from . import ndla_utils


def terraform_base_dir(env: str) -> str:
    return (
        os.path.join(settings.terraform_kubernetes_dir, env)
        if settings.config_path is not None
        else None
    )


def terraform_env_dir(env: str, state: str) -> str:
    return os.path.join(terraform_base_dir(env), state)


def terraform_env_dirs(env: str) -> list[str]:
    base_path = terraform_base_dir(env)
    return [os.path.join(base_path, "main"), os.path.join(base_path, "kubernetes")]


terraform_initalized: dict[str, bool] = {}


def initialize_terraform(path: str) -> None:
    """Helper to only do terraform initialization once."""
    print(f"Initializing state for {path}")
    if not terraform_initalized.get(path, False):
        with ndla_utils.cd(path):
            c = subprocess.call("terraform init", shell=True)
            if c == 0:
                terraform_initalized[path] = True
