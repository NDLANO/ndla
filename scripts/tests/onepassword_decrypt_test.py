import argparse
import os
import subprocess
from pathlib import Path

import pytest

from pyshare.onepassword.subcommands.decrypt import Decrypt
from pyshare.onepassword.util.onepasswordfile import OnePasswordFile


@pytest.fixture
def recorded_commands(monkeypatch: pytest.MonkeyPatch) -> list[list[str]]:
    commands: list[list[str]] = []

    def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        commands.append(cmd)
        in_file = cmd[cmd.index("--in-file") + 1]
        out_file = cmd[cmd.index("--out-file") + 1]
        with open(out_file, "w") as fp:
            fp.write(f"injected {Path(in_file).read_text()}")
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    return commands


def _make_files(
    tmp_path: Path, encrypted: str, decrypted: str | None, decrypted_is_newer: bool
) -> Path:
    encrypted_path = tmp_path / "secret.yml.op"
    encrypted_path.write_text(encrypted)
    if decrypted is not None:
        decrypted_path = tmp_path / "secret.yml"
        decrypted_path.write_text(decrypted)
        encrypted_mtime = encrypted_path.stat().st_mtime
        offset = 10 if decrypted_is_newer else -10
        os.utime(decrypted_path, (encrypted_mtime + offset, encrypted_mtime + offset))
    return encrypted_path


def _decrypt(encrypted_path: Path, force_reload: bool = False) -> None:
    args = argparse.Namespace(
        secret_file=[str(encrypted_path)], force_reload=force_reload
    )
    Decrypt(args).start()


def test_decrypts_when_decrypted_file_is_missing(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    encrypted_path = _make_files(tmp_path, "v1", None, decrypted_is_newer=False)

    _decrypt(encrypted_path)

    assert len(recorded_commands) == 1
    assert (tmp_path / "secret.yml").read_text() == "injected v1"


def test_decrypts_when_decrypted_file_is_out_of_date(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    encrypted_path = _make_files(
        tmp_path, "v2", "injected v1", decrypted_is_newer=False
    )

    _decrypt(encrypted_path)

    assert len(recorded_commands) == 1
    assert (tmp_path / "secret.yml").read_text() == "injected v2"


def test_skips_when_decrypted_file_is_up_to_date(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    encrypted_path = _make_files(tmp_path, "v1", "injected v1", decrypted_is_newer=True)

    _decrypt(encrypted_path)

    assert recorded_commands == []


def test_force_reload_decrypts_up_to_date_file(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    encrypted_path = _make_files(tmp_path, "v1", "stale", decrypted_is_newer=True)

    _decrypt(encrypted_path, force_reload=True)

    assert len(recorded_commands) == 1
    assert (tmp_path / "secret.yml").read_text() == "injected v1"


def test_overwriting_passes_force_to_op(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    encrypted_path = _make_files(
        tmp_path, "v2", "injected v1", decrypted_is_newer=False
    )

    _decrypt(encrypted_path)

    assert "--force" in recorded_commands[0]


def test_onepassword_file_reinjects_out_of_date_file(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    encrypted_path = _make_files(
        tmp_path, "v2", "injected v1", decrypted_is_newer=False
    )

    op_file = OnePasswordFile(str(encrypted_path))

    assert op_file.content == "injected v2"
    assert len(recorded_commands) == 1
    assert "--force" in recorded_commands[0]


def test_onepassword_file_skips_up_to_date_file(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    encrypted_path = _make_files(tmp_path, "v1", "injected v1", decrypted_is_newer=True)

    op_file = OnePasswordFile(str(encrypted_path))

    assert op_file.content == "injected v1"
    assert recorded_commands == []


def test_onepassword_file_injects_once_for_repeated_access(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    encrypted_path = _make_files(
        tmp_path, "v2", "injected v1", decrypted_is_newer=False
    )

    op_file = OnePasswordFile(str(encrypted_path))
    _ = op_file.content
    _ = op_file.content
    _ = op_file.decrypted_path

    assert len(recorded_commands) == 1


def test_onepassword_file_force_injects_up_to_date_file(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    encrypted_path = _make_files(tmp_path, "v1", "stale", decrypted_is_newer=True)

    op_file = OnePasswordFile(str(encrypted_path), force=True, lazy=False)

    assert len(recorded_commands) == 1
    assert op_file.content == "injected v1"


def test_onepassword_file_without_encrypted_file_keeps_decrypted_file(
    tmp_path: Path, recorded_commands: list[list[str]]
) -> None:
    decrypted_path = tmp_path / "secret.yml"
    decrypted_path.write_text("hand written")

    op_file = OnePasswordFile(str(decrypted_path))

    assert op_file.content == "hand written"
    assert recorded_commands == []
