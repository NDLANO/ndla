import json
import os
import subprocess

from . import ndla_settings as settings
from . import ndla_utils


def tofu_base_dir(env: str) -> str:
    return os.path.join(settings.tofu_live_dir, env)


def tofu_env_dirs(env: str) -> list[str]:
    stack_dir = os.path.join(tofu_base_dir(env), ".terragrunt-stack")
    return [os.path.join(stack_dir, "aws"), os.path.join(stack_dir, "kubernetes")]


stacks_generated: set[str] = set()


def generate_stack(env: str) -> None:
    env_dir = tofu_base_dir(env)
    if env_dir not in stacks_generated:
        with ndla_utils.cd(env_dir):
            if subprocess.call(["terragrunt", "stack", "generate"]) != 0:
                ndla_utils.fail_with_message(
                    f"terragrunt stack generate failed in {env_dir}"
                )
        stacks_generated.add(env_dir)


def stack_units(env: str) -> list[str]:
    """Return the names of the units in the environment's stack, in dependency order."""
    env_dir = tofu_base_dir(env)
    generate_stack(env)
    with ndla_utils.cd(env_dir):
        result = subprocess.run(
            ["terragrunt", "find", "--dag", "--json"], stdout=subprocess.PIPE
        )
    if result.returncode != 0:
        ndla_utils.fail_with_message(f"terragrunt find failed in {env_dir}")
    return [
        os.path.basename(c["path"])
        for c in json.loads(result.stdout)
        if c["type"] == "unit"
    ]
