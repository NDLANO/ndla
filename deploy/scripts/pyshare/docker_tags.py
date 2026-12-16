from __future__ import annotations

import re
from collections.abc import Iterable

"""Common helpers for Docker image tags used across NDLA tooling."""

COMMIT_TAG_PATTERN = re.compile(r"^[0-9a-f]{7}$")
COMMIT_BRANCH_TAG_PATTERN = re.compile(
    r"^(?P<commit>[0-9a-f]{7})-branch-(?P<branch>[a-z0-9_.-]+)$"
)


def build_commit_branch_tag(commit_tag: str, branch_tag: str | None) -> str | None:
    """Create a branch descriptor tag when both commit and branch are known."""
    if not branch_tag or not commit_tag:
        return None
    if not COMMIT_TAG_PATTERN.fullmatch(commit_tag):
        return None
    return f"{commit_tag}-branch-{branch_tag}"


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
