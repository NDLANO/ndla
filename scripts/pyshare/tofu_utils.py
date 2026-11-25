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
stacks_generated: set[str] = set()


def generate_stack(env_dir: str) -> None:
    if env_dir not in stacks_generated:
        with ndla_utils.cd(env_dir):
            if subprocess.call(["terragrunt", "stack", "generate"]) != 0:
                ndla_utils.fail_with_message(
                    f"terragrunt stack generate failed in {env_dir}"
                )
        stacks_generated.add(env_dir)


def initialize_tofu(path: str) -> None:
    """Helper to only do OpenTofu initialization once."""
    print(f"Initializing state for {path}")
    if not tofu_initalized.get(path, False):
        generate_stack(os.path.dirname(path))
        with ndla_utils.cd(path):
            c = subprocess.call(["terragrunt", "run", "--", "init"])
            if c == 0:
                tofu_initalized[path] = True
