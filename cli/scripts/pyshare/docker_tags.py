from __future__ import annotations

import re
from collections.abc import Iterable

"""Common helpers for Docker image tags used across NDLA tooling."""

MAX_TAG_LENGTH = 128

# Images are tagged with the full commit hash. Older images are tagged with its first 7 characters.
_COMMIT_TAG = r"[0-9a-f]{40}|[0-9a-f]{7}"
COMMIT_TAG_PATTERN = re.compile(rf"^(?:{_COMMIT_TAG})$")
COMMIT_BRANCH_TAG_PATTERN = re.compile(
    rf"^(?P<commit>{_COMMIT_TAG})-branch-(?P<branch>[a-z0-9_.-]+)$"
)
# Also matches tags with a suffix, like <commit>-linux-arm64 and <commit>-branch-main
COMMIT_TAG_PREFIX_PATTERN = re.compile(rf"^(?:{_COMMIT_TAG})(?=-|$)")
COMMIT_HASH_PATTERN = re.compile(r"^[0-9a-f]{7,40}$")


def short_tag(tag: str) -> str:
    """Abbreviate the commit hash in a tag for display. Other tags are returned as they are."""
    return COMMIT_TAG_PREFIX_PATTERN.sub(lambda match: match.group()[:7], tag)


def build_commit_branch_tag(commit_tag: str, branch_tag: str | None) -> str | None:
    """Create a branch descriptor tag when both commit and branch are known."""
    if not branch_tag or not commit_tag:
        return None
    if not COMMIT_TAG_PATTERN.fullmatch(commit_tag):
        return None
    return f"{commit_tag}-branch-{branch_tag}"[:MAX_TAG_LENGTH]


def extract_branch_from_tags(
    tags: Iterable[str], commit_tag: str | None = None
) -> str | None:
    """Return the encoded branch name from the provided tags, if present."""
    for tag in tags:
        if not tag:
            continue
        match = COMMIT_BRANCH_TAG_PATTERN.fullmatch(tag)
        if not match:
            continue
        if commit_tag and match.group("commit") != commit_tag:
            continue
        return match.group("branch")
    return None
