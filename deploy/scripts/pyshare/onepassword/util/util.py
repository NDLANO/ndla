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


def decrypted_file_is_out_of_date(path: str) -> bool:
    """Whether the decrypted counterpart of an encrypted file is missing or older than the encrypted file."""
    encrypted_path = with_extension(path)
    decrypted_path = without_extension(path)

    if not os.path.exists(decrypted_path):
        return True

    return os.path.getmtime(encrypted_path) > os.path.getmtime(decrypted_path)


def find_encrypted_files() -> list[str]:
    encrypted_files = []
    for root, dirs, files in os.walk(ndla_deploy_path):
        for file in files:
            if file.endswith(".op"):
                full_path = os.path.join(root, file)
                encrypted_files.append(full_path)
    return encrypted_files
