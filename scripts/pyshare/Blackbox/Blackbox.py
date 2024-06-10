import subprocess
from dataclasses import dataclass
from typing import Any, IO

from ..ndla_settings import ndla_deploy_path

"""File containing helper methods and classes to interact with blackbox"""


def __print_blackbox_missing_error() -> None:
    print(
        "Got error when trying to access blackbox. You have it installed? (see the Secrets section of README.md for details)"
    )


@dataclass
class BlackboxOptions:
    """Shared options that are commonly passed to a blackbox process"""

    cwd: str | None = None
    hide_output: bool = True

    @staticmethod
    def default() -> "BlackboxOptions":
        return BlackboxOptions(cwd=None, hide_output=True)


def __blackbox_run_cmd(arguments: list[str], options: BlackboxOptions) -> None:
    try:
        stdout = subprocess.DEVNULL if options.hide_output else None
        stderr = subprocess.DEVNULL if options.hide_output else None
        if not options.cwd:
            cwd = ndla_deploy_path
        else:
            cwd = options.cwd

        subprocess.call(args=arguments, stdout=stdout, stderr=stderr, cwd=cwd)
    except subprocess.CalledProcessError as e:
        __print_blackbox_missing_error()
        raise e


def blackbox_decrypt_file(
    file_path: str, options: BlackboxOptions = BlackboxOptions.default()
) -> None:
    return __blackbox_run_cmd(["blackbox_decrypt_file", file_path], options)


def blackbox_edit_start(
    file_path: str, options: BlackboxOptions = BlackboxOptions.default()
) -> None:
    return __blackbox_run_cmd(["blackbox_edit_start", file_path], options)


def blackbox_edit_end(
    file_path: str, options: BlackboxOptions = BlackboxOptions.default()
) -> None:
    return __blackbox_run_cmd(["blackbox_edit_end", file_path], options)


def blackbox_read_file(file_path: str, cwd: str | None) -> bytes:
    try:
        if not cwd:
            cwd = ndla_deploy_path
        return subprocess.check_output(
            args=["blackbox_cat", file_path],
            stderr=subprocess.DEVNULL,
            cwd=cwd,
        )
    except subprocess.CalledProcessError as e:
        __print_blackbox_missing_error()
        raise e


class BlackboxEditFile:
    """Helper to edit a file with blackbox.
    Usage:
    ```
    with BlackboxEditFile("some_file.json") as f:
      json.dump({"some-data": 1}, f)
    ```
    """

    fd: IO[Any] | None = None

    def __init__(
        self,
        file_path: str,
        mode: str,
        options: BlackboxOptions = BlackboxOptions.default(),
    ):
        self.mode = mode
        self.file_path = file_path
        self.options = options

    def __enter__(self) -> IO[Any]:
        blackbox_edit_start(self.file_path, self.options)
        self.fd = open(self.file_path, self.mode)
        return self.fd

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        blackbox_edit_end(self.file_path, self.options)
        blackbox_decrypt_file(self.file_path, self.options)

        if self.fd:
            self.fd.close()
