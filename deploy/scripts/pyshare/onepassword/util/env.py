import os

import dotenv

from .onepasswordfile import OnePasswordFile
from ...ndla_paths import DEPLOY_ENVIRONMENT_FILE


def __decrypt_encrypted_files() -> None:
    """Decrypt all files encrypted with 1password"""
    if os.environ.get("NDLA_DISABLE_DECRYPT") == "true":
        return

    always_decrypt = os.environ.get("NDLA_ALWAYS_DECRYPT") == "true"
    OnePasswordFile(DEPLOY_ENVIRONMENT_FILE, force=always_decrypt, lazy=False)


def load_env() -> None:
    __decrypt_encrypted_files()
    dotenv.load_dotenv(DEPLOY_ENVIRONMENT_FILE)
