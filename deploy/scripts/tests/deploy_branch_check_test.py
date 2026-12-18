import argparse
import os
import re
import subprocess
from pathlib import Path

import pytest
from pyshare import ndla_settings as settings
from pyshare import ndla_utils


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def _commit(repo: Path, path: str) -> None:
    file = repo / path
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open("a") as fp:
        fp.write("change\n")
    _git(repo, "add", path)
    _git(repo, "commit", "--quiet", "-m", f"change {path}")


def _args(command: str, subcommand: str | None = None) -> argparse.Namespace:
    return argparse.Namespace(command=command, subcommand=subcommand)


def _stderr(capsys: pytest.CaptureFixture[str]) -> str:
    return re.sub(r"\x1b\[[0-9;]*m", "", capsys.readouterr().err)


@pytest.fixture
def repos(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """An upstream repository and a clone of it whose deploy/ is NDLA_DEPLOY, next to infra/."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_AUTHOR_NAME", "Test")
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", "test@example.com")
    monkeypatch.setenv("GIT_COMMITTER_NAME", "Test")
    monkeypatch.setenv("GIT_COMMITTER_EMAIL", "test@example.com")
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setattr(settings, "runtime_env", "local")

    upstream = tmp_path / "upstream"
    upstream.mkdir()
    _git(upstream, "init", "--quiet", "--initial-branch=main")
    _commit(upstream, "deploy/README.md")
    _commit(upstream, "frontend/README.md")

    checkout = tmp_path / "checkout"
    _git(tmp_path, "clone", "--quiet", str(upstream), str(checkout))
    monkeypatch.setattr(settings, "ndla_deploy_path", str(checkout / "deploy"))
    monkeypatch.setattr(settings, "tofu_dir", str(checkout / "infra"))
    return upstream, checkout


def test_warns_about_deploy_and_infra_commits_on_fetched_main(
    repos: tuple[Path, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    upstream, checkout = repos
    _commit(upstream, "deploy/scripts/cli.py")
    _commit(upstream, "infra/main.tf")
    _git(checkout, "fetch", "--quiet")

    ndla_utils.check_deploy_branch(_args("deploy"))

    assert "'origin/main' has 2 commit(s) in deploy/ and infra/" in _stderr(capsys)


def test_ignores_commits_outside_deploy_and_infra(
    repos: tuple[Path, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    upstream, checkout = repos
    _commit(upstream, "frontend/app.ts")
    _commit(upstream, "backend/build.sbt")
    _git(checkout, "fetch", "--quiet")

    ndla_utils.check_deploy_branch(_args("deploy"))

    assert _stderr(capsys) == ""


def test_other_commands_do_not_fetch(
    repos: tuple[Path, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    upstream, checkout = repos
    origin_main = _git(checkout, "rev-parse", "origin/main")
    _commit(upstream, "infra/main.tf")

    ndla_utils.check_deploy_branch(_args("deploy"))

    assert _git(checkout, "rev-parse", "origin/main") == origin_main
    assert _stderr(capsys) == ""


def test_aws_apply_fetches_and_stops_when_not_confirmed(
    repos: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    upstream, _ = repos
    _commit(upstream, "infra/main.tf")
    monkeypatch.setattr(ndla_utils, "confirm", lambda *_, **__: False)

    with pytest.raises(SystemExit):
        ndla_utils.check_deploy_branch(_args("aws", "apply"))

    assert "'origin/main' has 1 commit(s) in deploy/ and infra/" in _stderr(capsys)


def test_aws_apply_continues_when_confirmed(
    repos: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    upstream, _ = repos
    _commit(upstream, "infra/main.tf")
    asked: list[str] = []
    monkeypatch.setattr(
        ndla_utils, "confirm", lambda msg, **_: asked.append(msg) or True
    )

    ndla_utils.check_deploy_branch(_args("aws", "apply"))

    assert asked == ["Do you want to continue?"]


def test_aws_apply_does_not_ask_without_deploy_or_infra_commits(
    repos: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    upstream, _ = repos
    _commit(upstream, "frontend/app.ts")
    monkeypatch.setattr(ndla_utils, "confirm", pytest.fail)

    ndla_utils.check_deploy_branch(_args("aws", "apply"))


def test_aws_apply_compares_with_local_main_when_fetch_fails(
    repos: tuple[Path, Path],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    upstream, checkout = repos
    _commit(upstream, "infra/main.tf")
    _git(checkout, "fetch", "--quiet")
    _git(checkout, "remote", "set-url", "origin", str(tmp_path / "missing"))
    monkeypatch.setattr(ndla_utils, "confirm", lambda *_, **__: True)

    ndla_utils.check_deploy_branch(_args("aws", "apply"))

    captured = capsys.readouterr()
    assert "Could not fetch 'main' from origin" in captured.out
    assert "has 1 commit(s) in deploy/ and infra/" in re.sub(
        r"\x1b\[[0-9;]*m", "", captured.err
    )


def test_skips_on_ci(
    repos: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    upstream, checkout = repos
    _commit(upstream, "infra/main.tf")
    _git(checkout, "fetch", "--quiet")
    monkeypatch.setenv("CI", "true")
    monkeypatch.setattr(ndla_utils, "confirm", pytest.fail)

    ndla_utils.check_deploy_branch(_args("aws", "apply"))

    assert _stderr(capsys) == ""


def test_skips_outside_a_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setattr(settings, "runtime_env", "local")
    monkeypatch.setattr(settings, "ndla_deploy_path", str(tmp_path / "missing"))

    ndla_utils.check_deploy_branch(_args("deploy"))
