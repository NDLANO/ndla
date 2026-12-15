import os

import dotenv
import json

from git import Repo

from .onepasswordfile import OnePasswordFile
from ...ndla_paths import (
    encrypted_version_path,
    ndla_deploy_path,
    DEPLOY_ENVIRONMENT_FILE,
)


def __should_attempt_skip_decrypt() -> bool:
    if not os.path.exists(encrypted_version_path):
        return False
    if os.environ.get("NDLA_ALWAYS_DECRYPT") == "true":
        return False

    return True


def __save_encrypted_version(current_git_version: str) -> None:
    with open(encrypted_version_path, "w") as enc:
        encrypted_version = {"version": current_git_version}
        json.dump(encrypted_version, enc)


def __decrypt_encrypted_files() -> None:
    """Decrypt all files encrypted with 1password"""
    if os.environ.get("NDLA_DISABLE_DECRYPT") == "true":
        return

    repo = Repo(path=ndla_deploy_path, search_parent_directories=True)
    current_git_version = repo.head.commit.hexsha

    if __should_attempt_skip_decrypt():
        with open(encrypted_version_path) as enc:
            encrypted_version = json.load(enc)
        if encrypted_version.get("version") == current_git_version:
            return

    OnePasswordFile(DEPLOY_ENVIRONMENT_FILE, force=True, lazy=False)
    __save_encrypted_version(current_git_version)


def load_env() -> None:
    __decrypt_encrypted_files()
    dotenv.load_dotenv(DEPLOY_ENVIRONMENT_FILE)
