from pathlib import Path
from typing import Any
from unittest.mock import Mock

import git
import pytest
from pyshare import deploy, ndla_settings
from pyshare.componentinfo import ComponentInfo
from pyshare.deploy_helpers import deploy_notices
from pyshare.deploy_helpers.deploy_notices import (
    CommitNotice,
    DeployNoticeLookupError,
    FlaggedCommit,
    MonorepoHistory,
    find_deploy_notices,
    format_deploy_notices,
    parse_commit_notices,
    report_deploy_notices,
)
from pyshare.migrating.deployments import DeploymentRevision, MigrateDeployments

OLD_SHA = "1482cfe"
NEW_SHA = "f384487"
AUTHOR = git.Actor("Test", "test@example.com")


def _commit_files(repo: git.Repo, message: str, *paths: str) -> str:
    root = Path(repo.working_dir)
    for path in paths:
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text((file.read_text() if file.exists() else "") + message + "\n")
    repo.index.add([str(root / path) for path in paths])
    commit = repo.index.commit(
        message, author=AUTHOR, committer=AUTHOR, skip_hooks=True
    )
    return commit.hexsha[:7]


@pytest.fixture
def monorepo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> git.Repo:
    repo = git.Repo.init(tmp_path / "ndla")
    monkeypatch.setattr(ndla_settings, "monorepo_root", repo.working_dir)
    return repo


@pytest.fixture
def history(monorepo: git.Repo) -> dict[str, str]:
    return {
        "base": _commit_files(
            monorepo,
            "chore: initial",
            "backend/article-api/a",
            "backend/image-api/a",
            "backend/common/a",
            "frontend/ndla-frontend/a",
            "frontend/packages/a",
            "mise.toml",
        ),
        "article": _commit_files(
            monorepo, "feat(article-api)!: drop v1", "backend/article-api/a"
        ),
        "image": _commit_files(
            monorepo, "feat(image-api)!: drop v1", "backend/image-api/a"
        ),
        "common": _commit_files(
            monorepo,
            "fix: move dto\n\nDEPLOY NOTICE: deploy myndla-api first",
            "backend/common/a",
        ),
        "packages": _commit_files(
            monorepo, "feat(packages)!: new theme", "frontend/packages/a"
        ),
        "root": _commit_files(monorepo, "chore!: bump java", "mise.toml"),
        "unflagged": _commit_files(monorepo, "fix: typo", "backend/article-api/a"),
        "head": _commit_files(
            monorepo, "feat(ndla-frontend)!: new layout", "frontend/ndla-frontend/a"
        ),
    }


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("feat!: drop v1 endpoints (#12)", [CommitNotice("BREAKING", "")]),
        ("fix(article-api)!: rename field", [CommitNotice("BREAKING", "")]),
        (
            "Squashed PR (#13)\n\n* feat(image-api)!: drop old route\n* chore: tidy",
            [CommitNotice("BREAKING", "feat(image-api)!: drop old route")],
        ),
        (
            "feat: new field\n\nBREAKING CHANGE: clients must send the field",
            [CommitNotice("BREAKING CHANGE", "clients must send the field")],
        ),
        (
            "feat: new field\n\nBREAKING-CHANGE: clients must send the field",
            [CommitNotice("BREAKING CHANGE", "clients must send the field")],
        ),
        (
            "feat: new field\n\nBREAKING: old field removed",
            [CommitNotice("BREAKING", "old field removed")],
        ),
        (
            "feat: new field\n\nDeploy notice: deploy myndla-api first",
            [CommitNotice("DEPLOY NOTICE", "deploy myndla-api first")],
        ),
        (
            "feat: new field\n\nDEPLOY-NOTICE:\nrun the reindex job\nafter deploying\n\nMore text",
            [CommitNotice("DEPLOY NOTICE", "run the reindex job\nafter deploying")],
        ),
        (
            "feat: x\n\nDEPLOY NOTICE: reindex\nCo-authored-by: someone <a@b.c>",
            [CommitNotice("DEPLOY NOTICE", "reindex")],
        ),
        (
            "feat!: x\n\nDEPLOY NOTICE: reindex",
            [CommitNotice("BREAKING", ""), CommitNotice("DEPLOY NOTICE", "reindex")],
        ),
    ],
)
def test_parse_commit_notices_finds_flags(
    message: str, expected: list[CommitNotice]
) -> None:
    assert parse_commit_notices(message) == expected


@pytest.mark.parametrize(
    "message",
    [
        "feat: add learningpaths to export (#1015)\n\nThis lets that endpoint\nchange without breaking the data dump.",
        "chore(deps): update pnpm to v12.25.1 (#1024)\n\nCo-authored-by: renovate[bot] <29139614+renovate[bot]@users.noreply.github.com>",
        "fix: handle breaking: true in config",
        "",
    ],
)
def test_parse_commit_notices_ignores_prose(message: str) -> None:
    assert parse_commit_notices(message) == []


@pytest.mark.parametrize(
    ("component", "expected"),
    [
        (
            "article-api",
            ["feat(article-api)!: drop v1", "fix: move dto", "chore!: bump java"],
        ),
        (
            "image-api",
            ["feat(image-api)!: drop v1", "fix: move dto", "chore!: bump java"],
        ),
        (
            "ndla-frontend",
            [
                "feat(packages)!: new theme",
                "chore!: bump java",
                "feat(ndla-frontend)!: new layout",
            ],
        ),
        ("graphql-api", ["feat(packages)!: new theme", "chore!: bump java"]),
    ],
)
def test_find_deploy_notices_lists_flagged_commits_relevant_to_component(
    history: dict[str, str], component: str, expected: list[str]
) -> None:
    flagged = find_deploy_notices(component, history["base"], history["head"])

    assert [commit.subject for commit in flagged] == expected
    assert not any(commit.rolled_back for commit in flagged)


def test_find_deploy_notices_handles_old_and_full_tags(
    monorepo: git.Repo, history: dict[str, str]
) -> None:
    new = monorepo.commit(history["head"]).hexsha

    flagged = find_deploy_notices("article-api", history["base"], new)

    assert flagged == find_deploy_notices(
        "article-api", history["base"], history["head"]
    )
    assert f"{history['base']} -> {new[:7]} includes" in format_deploy_notices(
        "article-api", history["base"], new, flagged
    )


def test_find_deploy_notices_reports_rolled_back_commits(
    history: dict[str, str],
) -> None:
    flagged = find_deploy_notices("article-api", history["head"], history["base"])

    assert [commit.subject for commit in flagged] == [
        "feat(article-api)!: drop v1",
        "fix: move dto",
        "chore!: bump java",
    ]
    assert all(commit.rolled_back for commit in flagged)


def test_find_deploy_notices_fetches_missing_commits(
    tmp_path: Path, monorepo: git.Repo, monkeypatch: pytest.MonkeyPatch
) -> None:
    base = _commit_files(monorepo, "chore: initial", "backend/article-api/a")
    local = git.Repo.clone_from(monorepo.working_dir, tmp_path / "local")
    new = _commit_files(
        monorepo, "feat(article-api)!: drop v1", "backend/article-api/a"
    )
    monkeypatch.setattr(ndla_settings, "monorepo_root", local.working_dir)

    flagged = find_deploy_notices("article-api", base, new)

    assert [commit.subject for commit in flagged] == ["feat(article-api)!: drop v1"]


def test_find_deploy_notices_fails_when_commit_is_unknown(
    tmp_path: Path, monorepo: git.Repo, monkeypatch: pytest.MonkeyPatch
) -> None:
    base = _commit_files(monorepo, "chore: initial", "backend/article-api/a")
    local = git.Repo.clone_from(monorepo.working_dir, tmp_path / "local")
    monkeypatch.setattr(ndla_settings, "monorepo_root", local.working_dir)

    with pytest.raises(DeployNoticeLookupError, match="not found"):
        find_deploy_notices("article-api", base, "deadbee")


@pytest.mark.parametrize(
    ("component", "old_tag", "new_tag"),
    [
        ("article-api", "main", NEW_SHA),
        ("article-api", OLD_SHA, "latest"),
        ("article-api", OLD_SHA, OLD_SHA),
        ("matomo", OLD_SHA, NEW_SHA),
    ],
)
def test_find_deploy_notices_skips_uncheckable_ranges(
    monkeypatch: pytest.MonkeyPatch, component: str, old_tag: str, new_tag: str
) -> None:
    open_history = Mock()
    monkeypatch.setattr(MonorepoHistory, "open", open_history)

    assert find_deploy_notices(component, old_tag, new_tag) == []
    open_history.assert_not_called()


@pytest.mark.parametrize("root", [None, "not-a-repo"])
def test_monorepo_history_requires_a_checkout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, root: str | None
) -> None:
    if root:
        (tmp_path / root).mkdir()
    monkeypatch.setattr(
        ndla_settings, "monorepo_root", str(tmp_path / root) if root else None
    )

    with pytest.raises(DeployNoticeLookupError):
        MonorepoHistory.open()


def test_report_deploy_notices_warns_once_without_checkout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    warnings: list[str] = []
    monkeypatch.setattr(ndla_settings, "monorepo_root", None)
    monkeypatch.setattr(
        deploy_notices, "warning_message", lambda msg: warnings.append(str(msg))
    )

    found = report_deploy_notices(
        [("article-api", OLD_SHA, NEW_SHA), ("image-api", OLD_SHA, NEW_SHA)]
    )

    assert found is False
    assert len(warnings) == 1


def test_report_deploy_notices_ignores_uncheckable_ranges(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    warnings: list[str] = []
    monkeypatch.setattr(ndla_settings, "monorepo_root", None)
    monkeypatch.setattr(
        deploy_notices, "warning_message", lambda msg: warnings.append(str(msg))
    )

    assert report_deploy_notices([("matomo", OLD_SHA, NEW_SHA)]) is False
    assert warnings == []


def test_report_deploy_notices_warns_and_continues_on_lookup_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    warnings: list[str] = []
    flagged = FlaggedCommit("a" * 40, "feat!: x", [CommitNotice("BREAKING", "")])

    def fake_find(
        component: str, _old: str, _new: str, _history: MonorepoHistory
    ) -> list[FlaggedCommit]:
        if component == "image-api":
            raise DeployNoticeLookupError("boom")
        return [flagged] if component == "article-api" else []

    monkeypatch.setattr(MonorepoHistory, "open", Mock())
    monkeypatch.setattr(deploy_notices, "find_deploy_notices", fake_find)
    monkeypatch.setattr(
        deploy_notices, "warning_message", lambda msg: warnings.append(str(msg))
    )

    found = report_deploy_notices(
        [
            ("image-api", OLD_SHA, NEW_SHA),
            ("article-api", OLD_SHA, NEW_SHA),
            ("audio-api", OLD_SHA, NEW_SHA),
        ]
    )

    assert found is True
    assert "boom" in warnings[0]
    assert "article-api 1482cfe -> f384487" in warnings[1]
    assert len(warnings) == 2


def test_confirm_deploy_notices_declines_without_stdin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def no_stdin(*_args: Any, **_kwargs: Any) -> bool:
        raise EOFError

    monkeypatch.setattr(deploy_notices, "confirm", no_stdin)

    assert deploy_notices.confirm_deploy_notices("Deploy anyway?") is False


def _deploy_command(
    monkeypatch: pytest.MonkeyPatch,
    *,
    found: bool,
    confirmed: bool,
    assume_yes: bool = False,
) -> tuple[deploy.Deploy, Mock, Mock, Mock]:
    kubectl = Mock()
    kubectl.get_deployment.return_value = {
        "spec": {
            "template": {
                "spec": {
                    "containers": [
                        {"name": "article-api", "image": f"ndla/article-api:{OLD_SHA}"}
                    ]
                }
            }
        }
    }
    report = Mock(return_value=found)
    confirm = Mock(return_value=confirmed)
    monkeypatch.setattr(deploy, "report_deploy_notices", report)
    monkeypatch.setattr(deploy, "confirm_deploy_notices", confirm)

    command = deploy.Deploy(Mock())
    command.kubectl = kubectl
    command.assume_yes = assume_yes
    return command, kubectl, report, confirm


def test_deploy_cancels_when_notices_are_declined(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    command, kubectl, report, _confirm = _deploy_command(
        monkeypatch, found=True, confirmed=False
    )

    with pytest.raises(SystemExit):
        command._update_deployment_image(
            ComponentInfo("test", "article-api", NEW_SHA), "5m0s", check_notices=True
        )

    report.assert_called_once_with([("article-api", OLD_SHA, NEW_SHA)])
    kubectl.set_deployment_image.assert_not_called()


def test_deploy_continues_when_notices_are_confirmed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    command, kubectl, _report, confirm = _deploy_command(
        monkeypatch, found=True, confirmed=True
    )

    command._update_deployment_image(
        ComponentInfo("test", "article-api", NEW_SHA), "5m0s", check_notices=True
    )

    confirm.assert_called_once()
    kubectl.set_deployment_image.assert_called_once()


@pytest.mark.parametrize(("found", "assume_yes"), [(True, True), (False, False)])
def test_deploy_does_not_prompt_when_skipped_or_nothing_found(
    monkeypatch: pytest.MonkeyPatch, found: bool, assume_yes: bool
) -> None:
    command, kubectl, report, confirm = _deploy_command(
        monkeypatch, found=found, confirmed=False, assume_yes=assume_yes
    )

    command._update_deployment_image(
        ComponentInfo("test", "article-api", NEW_SHA), "5m0s", check_notices=True
    )

    report.assert_called_once()
    confirm.assert_not_called()
    kubectl.set_deployment_image.assert_called_once()


def test_deploy_skips_notice_check_unless_requested(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    command, kubectl, report, _confirm = _deploy_command(
        monkeypatch, found=True, confirmed=False
    )

    command._update_deployment_image(
        ComponentInfo("test", "article-api", NEW_SHA), "5m0s"
    )

    report.assert_not_called()
    kubectl.set_deployment_image.assert_called_once()


def test_migrate_checks_only_changed_versions() -> None:
    from_deployments = {
        "article-api": DeploymentRevision(f"ndla/article-api:{NEW_SHA}", NEW_SHA),
        "image-api": DeploymentRevision(f"ndla/image-api:{OLD_SHA}", OLD_SHA),
        "audio-api": DeploymentRevision(f"ndla/audio-api:{NEW_SHA}", NEW_SHA),
    }
    to_deployments = {
        "article-api": DeploymentRevision(f"ndla/article-api:{OLD_SHA}", OLD_SHA),
        "image-api": DeploymentRevision(f"ndla/image-api:{OLD_SHA}", OLD_SHA),
    }

    ranges = MigrateDeployments._changed_version_ranges(
        ["article-api", "image-api", "audio-api"], from_deployments, to_deployments
    )

    assert ranges == [("article-api", OLD_SHA, NEW_SHA)]
