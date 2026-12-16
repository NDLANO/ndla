from pathlib import Path
from unittest.mock import Mock

import git
import pytest
from pyshare import ndla_settings
from pyshare.deploy_helpers import commit_tags
from pyshare.deploy_helpers.commit_tags import expand_commit_tag
from pyshare.deploy_helpers.deploy_notices import CommitNotFoundError, MonorepoHistory
from pyshare.docker_tags import MAX_TAG_LENGTH, extract_branch_from_tags, short_tag
from pyshare.release import release

AUTHOR = git.Actor("Test", "test@example.com")
NEW = "7e91c558a326" + "0" * 28
COLLIDING = "7e91c55fffff" + "0" * 28
OLD_FULL = "14b05e8fe352" + "0" * 28
OLD = OLD_FULL[:7]


def _release(
    monkeypatch: pytest.MonkeyPatch, tags: list[str], commits: list[str]
) -> Mock:
    """Fake an ECR repository with `tags` and a local checkout with `commits`."""
    ecr = Mock()
    ecr.get_tags.return_value = tags
    ecr.get_image_by_tag.side_effect = lambda _repo, wanted: (
        {"imageTags": wanted} if wanted[0] in tags else None
    )

    def resolve(rev: str) -> Mock:
        matches = [commit for commit in commits if commit.startswith(rev)]
        if len(matches) != 1:
            raise CommitNotFoundError
        return Mock(hexsha=matches[0])

    monkeypatch.setattr(MonorepoHistory, "open", lambda: Mock(resolve=resolve))
    monkeypatch.setattr(
        commit_tags,
        "ECR",
        lambda: Mock(__enter__=lambda _: ecr, __exit__=lambda *_: None),
    )
    return ecr


COMMITS = [
    (NEW[:7], NEW),
    (NEW[:10], NEW),
    (NEW, NEW),
    (OLD, OLD),
    (OLD_FULL[:10], OLD),
    (OLD_FULL, OLD),
]
TAGS = ["main", "latest", NEW, f"{NEW}-branch-main", f"{NEW}-linux-arm64", OLD]


@pytest.mark.parametrize(("commit", "expected"), COMMITS)
def test_expand_commit_tag_matches_new_and_old_images(
    monkeypatch: pytest.MonkeyPatch, commit: str, expected: str
) -> None:
    ecr = _release(monkeypatch, TAGS, [NEW, OLD_FULL])
    assert expand_commit_tag("image-api", commit) == expected
    ecr.get_tags.assert_not_called()


@pytest.mark.parametrize(("commit", "expected"), COMMITS)
def test_expand_commit_tag_works_without_the_commit_in_the_checkout(
    monkeypatch: pytest.MonkeyPatch, commit: str, expected: str
) -> None:
    _release(monkeypatch, TAGS, [])
    assert expand_commit_tag("image-api", commit) == expected


def test_expand_commit_tag_finds_the_released_one_of_colliding_commits(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _release(monkeypatch, [NEW], [NEW, COLLIDING])
    assert expand_commit_tag("image-api", NEW[:7]) == NEW


@pytest.mark.parametrize("other", [COLLIDING, COLLIDING[:7]])
def test_expand_commit_tag_fails_when_several_images_match(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], other: str
) -> None:
    _release(monkeypatch, [NEW, other], [NEW, COLLIDING])
    with pytest.raises(SystemExit):
        expand_commit_tag("image-api", NEW[:7])
    assert "several images" in capsys.readouterr().out

    assert expand_commit_tag("image-api", NEW) == NEW


@pytest.mark.parametrize("commit", ["deadbee", "deadbee" + "0" * 33])
@pytest.mark.parametrize("in_checkout", [True, False])
def test_expand_commit_tag_fails_when_not_released(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    commit: str,
    in_checkout: bool,
) -> None:
    commits = ["deadbee" + "0" * 33] if in_checkout else []
    _release(monkeypatch, [NEW, f"{commit}-linux-arm64"], commits)
    with pytest.raises(SystemExit):
        expand_commit_tag("image-api", commit)
    assert "No image of image-api" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("component", "tag"),
    [
        ("image-api", None),
        ("image-api", "latest"),
        ("image-api", "main"),
        ("image-api", "SNAPSHOT"),
        ("image-api", f"{NEW}-linux-arm64"),
        ("postgres", NEW[:7]),
        ("all", NEW[:7]),
    ],
)
def test_expand_commit_tag_leaves_other_tags(
    monkeypatch: pytest.MonkeyPatch, component: str, tag: str | None
) -> None:
    monkeypatch.setattr(commit_tags, "ECR", Mock(side_effect=AssertionError))
    assert expand_commit_tag(component, tag) == tag


def test_short_tag_only_abbreviates_commits() -> None:
    assert short_tag(NEW) == "7e91c55"
    assert short_tag(f"{NEW}-linux-arm64") == "7e91c55-linux-arm64"
    for tag in (OLD, "main", "v0.64.1.5", ""):
        assert short_tag(tag) == tag


def test_release_is_tagged_with_the_full_hash(tmp_path: Path) -> None:
    repo = git.Repo.init(tmp_path, initial_branch="main")
    commit = repo.index.commit("x", author=AUTHOR, committer=AUTHOR, skip_hooks=True)

    version, branch = getattr(release, "__get_release_info")(str(tmp_path))

    assert version == commit.hexsha
    assert release._build_tags(version, branch, release.DEFAULT_PLATFORMS) == [
        version,
        "main",
        f"{version}-branch-main",
        "latest",
    ]
    assert release._build_tags(version, branch, ["linux/arm64"]) == [
        f"{version}-linux-arm64"
    ]


def test_branch_tag_fits_in_a_docker_tag() -> None:
    tags = release._build_tags(NEW, "b" * 200, release.DEFAULT_PLATFORMS)

    assert max(len(tag) for tag in tags) <= MAX_TAG_LENGTH
    assert extract_branch_from_tags(tags, NEW) == "b" * 80


def test_missing_commit_is_not_downloaded_in_a_partial_clone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    origin = git.Repo.init(tmp_path / "origin", initial_branch="main")
    with origin.config_writer() as config:
        config.set_value("uploadpack", "allowFilter", "true")
        config.set_value("uploadpack", "allowAnySHA1InWant", "true")
    origin.index.commit("main", author=AUTHOR, committer=AUTHOR, skip_hooks=True)
    origin.git.checkout("-b", "deleted")
    deleted = origin.index.commit(
        "deleted", author=AUTHOR, committer=AUTHOR, skip_hooks=True
    ).hexsha
    origin.git.checkout("main")
    origin.git.branch("-D", "deleted")

    clone = git.Repo.clone_from(
        f"file://{origin.working_dir}", tmp_path / "ndla", filter="blob:none"
    )
    monkeypatch.setattr(ndla_settings, "monorepo_root", clone.working_dir)

    with pytest.raises(CommitNotFoundError):
        MonorepoHistory.open().resolve(deleted)
