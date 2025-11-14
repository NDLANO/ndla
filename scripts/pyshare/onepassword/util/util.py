import os

from ...ndla_paths import ndla_deploy_path


def with_extension(path: str) -> str:
    if path.endswith(".op"):
        return path
    return f"{path}.op"


def without_extension(path: str) -> str:
    if path.endswith(".op"):
        return path[:-3]
    return path


def find_encrypted_files() -> list[str]:
    encrypted_files = []
    for root, dirs, files in os.walk(ndla_deploy_path):
        for file in files:
            if file.endswith(".op"):
                full_path = os.path.join(root, file)
                encrypted_files.append(full_path)
    return encrypted_files
