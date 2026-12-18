from .util.onepasswordfile import OnePasswordFile


def onepassword_read_file(path: str) -> str:
    """Decrypt and read a 1Password-managed file."""
    op_file = OnePasswordFile(path)
    return op_file.content
