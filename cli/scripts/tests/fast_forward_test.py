from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import Mock

import git
import pytest
from pyshare import deploy, ndla_settings
from pyshare.componentinfo import ComponentInfo
from pyshare.deploy_helpers.deploy_notices import DeployNoticeLookupError
from pyshare.deploy_helpers.fast_forward import fast_forward_blocker
from pyshare.deploy_helpers.images import build_change_cause, deployed_at

AUTHOR = git.Actor("Test", "test@example.com")
NOW = datetime(2026, 12, 15, 12, 0, tzinfo=UTC)
MISSING_SHA = "0000000"
MISSING_FULL_SHA = "0" * 39 + "1"


@dataclass
class History:
    old: str
    branch: str
    new: str


def _image(tag: str) -> str:
    return f"registry/ndla/image-api:{tag}"


def _change_cause(tag: str, age: timedelta) -> str:
    return f"Deployed {_image(tag)} to test at {(NOW - age):%Y-%m-%dT%H:%M:%SZ}"


@pytest.fixture(params=[7, 40], ids=["old-tags", "full-tags"])
def history(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> History:
    origin = git.Repo.init(tmp_path / "origin", initial_branch="main")

    def commit(message: str) -> str:
        return origin.index.commit(
            message, author=AUTHOR, committer=AUTHOR, skip_hooks=True
        ).hexsha[: request.param]

    old = commit("old")
    origin.git.checkout("-b", "feature")
    branch = commit("branch")
    origin.git.checkout("main")
    new = commit("new")

    clone = origin.clone(str(tmp_path / "ndla"))
    monkeypatch.setattr(ndla_settings, "monorepo_root", clone.working_dir)
    return History(old, branch, new)


@pytest.mark.parametrize("suffix", ["", "-linux-arm64", "-branch-main"])
def test_older_build_is_replaced(history: History, suffix: str) -> None:
    assert fast_forward_blocker(_image(history.old + suffix), history.new, None) is None


def test_old_tag_is_replaced_by_full_tag(history: History) -> None:
    assert ndla_settings.monorepo_root is not None
    new = git.Repo(ndla_settings.monorepo_root).commit(history.new).hexsha

    assert fast_forward_blocker(_image(history.old[:7]), new, None) is None
    assert fast_forward_blocker(_image(history.branch[:7]), new, None) is not None


def test_same_build_is_not_blocked(history: History) -> None:
    assert fast_forward_blocker(_image(history.new), history.new, None) is None


def test_main_tag_is_replaced_without_checking_history(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ndla_settings, "monorepo_root", None)
    assert fast_forward_blocker(_image("main"), "1482cfe", None) is None


def test_newer_build_is_kept_regardless_of_age(history: History) -> None:
    blocker = fast_forward_blocker(
        _image(history.new),
        history.old,
        _change_cause(history.new, timedelta(days=30)),
        NOW,
    )
    assert blocker is not None
    assert "already includes" in blocker


@pytest.mark.parametrize("suffix", ["", "-linux-arm64"])
def test_branch_build_is_protected_until_it_expires(
    history: History, suffix: str
) -> None:
    tag = history.branch + suffix

    blocker = fast_forward_blocker(
        _image(tag), history.new, _change_cause(tag, timedelta(days=3, hours=23)), NOW
    )
    assert blocker is not None
    assert "protected until 2026-12-15 13:00 UTC" in blocker

    assert (
        fast_forward_blocker(
            _image(tag), history.new, _change_cause(tag, timedelta(days=4)), NOW
        )
        is None
    )


@pytest.mark.parametrize("tag", [MISSING_SHA, MISSING_FULL_SHA, "some-branch"])
def test_unknown_build_is_treated_as_branch_build(history: History, tag: str) -> None:
    recent = _change_cause(tag, timedelta(hours=1))
    expired = _change_cause(tag, timedelta(days=5))

    assert fast_forward_blocker(_image(tag), history.new, recent, NOW) is not None
    assert fast_forward_blocker(_image(tag), history.new, expired, NOW) is None


def test_branch_build_without_known_deploy_time_is_kept(history: History) -> None:
    other_image = _change_cause(history.old, timedelta(days=30))

    for change_cause in (None, other_image):
        blocker = fast_forward_blocker(
            _image(history.branch), history.new, change_cause, NOW
        )
        assert blocker is not None
        assert "protected until" not in blocker


def test_unreadable_history_raises(
    history: History, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(DeployNoticeLookupError):
        fast_forward_blocker(_image(history.old), MISSING_SHA, None)

    git.Repo(ndla_settings.monorepo_root).delete_remote("origin")
    with pytest.raises(DeployNoticeLookupError, match="fetching origin"):
        fast_forward_blocker(_image(MISSING_SHA), history.new, None)

    monkeypatch.setattr(ndla_settings, "monorepo_root", None)
    with pytest.raises(DeployNoticeLookupError):
        fast_forward_blocker(_image(history.old), history.new, None)


def test_deployed_at_reads_the_change_cause_ndla_deploy_writes() -> None:
    image = _image("1482cfe")
    change_cause = build_change_cause(
        ComponentInfo("test", "image-api", "1482cfe"), image
    )

    deployed = deployed_at(change_cause, image)
    assert deployed is not None
    assert abs(datetime.now(UTC) - deployed) < timedelta(minutes=1)


def _deploy_command(
    monkeypatch: pytest.MonkeyPatch, current_tag: str, change_cause: str | None
) -> tuple[deploy.Deploy, Mock, Mock]:
    kubectl = Mock()
    kubectl.get_deployment.return_value = {
        "metadata": {"annotations": {"kubernetes.io/change-cause": change_cause}},
        "spec": {
            "template": {
                "spec": {
                    "containers": [{"name": "image-api", "image": _image(current_tag)}]
                }
            }
        },
    }
    kubectl.get_cronjob_names.return_value = []
    hooks = Mock()
    monkeypatch.setattr(deploy, "environment_is_correctly_set_up", lambda: True)
    monkeypatch.setattr(deploy, "_validate_branch", lambda _ci, _assume_yes: None)
    monkeypatch.setattr(deploy, "run_post_deploy_hooks", hooks)

    command = deploy.Deploy(Mock())
    command.kubectl = kubectl
    command.fast_forward = True
    return command, kubectl, hooks


def test_deploy_skips_and_reports_when_blocked(
    history: History, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    command, kubectl, hooks = _deploy_command(monkeypatch, history.branch, None)

    command.deploy_component(ComponentInfo("test", "image-api", history.new))

    kubectl.set_deployment_image.assert_not_called()
    hooks.assert_not_called()
    assert f"{history.branch[:7]} is running" in summary.read_text()
    assert "ndla deploy test image-api latest" in summary.read_text()


def test_deploy_continues_when_fast_forward(
    history: History, monkeypatch: pytest.MonkeyPatch
) -> None:
    command, kubectl, hooks = _deploy_command(monkeypatch, history.old, None)

    command.deploy_component(ComponentInfo("test", "image-api", history.new))

    kubectl.set_deployment_image.assert_called_once()
    hooks.assert_called_once()


def test_deploy_replaces_branch_build_without_fast_forward(
    history: History, monkeypatch: pytest.MonkeyPatch
) -> None:
    command, kubectl, _hooks = _deploy_command(monkeypatch, history.branch, None)
    command.fast_forward = False

    command.deploy_component(ComponentInfo("test", "image-api", history.new))

    kubectl.set_deployment_image.assert_called_once()


def test_deploy_fails_when_history_cannot_be_read(
    history: History, monkeypatch: pytest.MonkeyPatch
) -> None:
    command, kubectl, _hooks = _deploy_command(monkeypatch, history.old, None)
    monkeypatch.setattr(ndla_settings, "monorepo_root", None)

    with pytest.raises(SystemExit):
        command.deploy_component(ComponentInfo("test", "image-api", history.new))

    kubectl.set_deployment_image.assert_not_called()


def test_deploy_fails_when_tools_are_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    command, kubectl, _hooks = _deploy_command(monkeypatch, "1482cfe", None)
    monkeypatch.setattr(deploy, "environment_is_correctly_set_up", lambda: False)

    with pytest.raises(SystemExit):
        command.deploy_component(ComponentInfo("test", "image-api", "f384487"))

    kubectl.set_deployment_image.assert_not_called()
