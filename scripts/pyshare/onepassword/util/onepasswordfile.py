import json
import os
import subprocess
from typing import Any

from ruamel.yaml.main import YAML

from .util import (
    decrypted_file_is_out_of_date,
    with_extension,
    without_extension,
)


class OnePasswordFile:
    def __init__(self, path: str, force: bool = False, lazy: bool = True) -> None:
        self.decrypted = False
        self.enc_path = with_extension(path)
        self.dec_path = without_extension(path)
        self.force = force
        if not lazy:
            self.__decrypt_single_file()

    def __decrypt_single_file(self) -> bool:
        if self.decrypted:
            return True

        if not os.path.exists(self.enc_path):
            return os.path.exists(self.dec_path)

        if not self.force and not decrypted_file_is_out_of_date(self.enc_path):
            self.decrypted = True
            return True

        cmd = [
            "op",
            "inject",
            "--force",
            "--in-file",
            self.enc_path,
            "--out-file",
            self.dec_path,
        ]
        subprocess.run(cmd, check=True)
        self.decrypted = True
        return True

    @property
    def decrypted_path(self) -> str:
        self.__decrypt_single_file()
        return self.dec_path

    @property
    def content(self) -> str:
        self.__decrypt_single_file()
        with open(self.dec_path) as fp:
            return fp.read()

    @property
    def json_content(self) -> Any:
        self.__decrypt_single_file()
        with open(self.dec_path) as fp:
            return json.load(fp)

    @property
    def yaml_content(self) -> Any:
        self.__decrypt_single_file()
        with open(self.dec_path) as fp:
            yaml = YAML(typ="safe", pure=True)
            return yaml.load(fp)


class OnePasswordReferenceFile:
    def __init__(self, ref: str, lazy: bool = True) -> None:
        self.ref = ref
        self.lazy = lazy

    def __fetch_content(self) -> str:
        cmd = ["op", "read", self.ref]
        output_bytes = subprocess.check_output(cmd)
        return str(output_bytes, "utf-8")

    def ensure_file_exists(self, path: str, chmod: int | None = None) -> None:
        content = self.__fetch_content()
        with open(path, "w") as fp:
            fp.write(content)
        if chmod is not None:
            os.chmod(path, chmod)


def onepassword_reference_string(ref: str) -> str:
    cmd = ["op", "read", ref, "--no-newline"]
    output_bytes = subprocess.check_output(cmd)
    return str(output_bytes, "utf-8")
