from datetime import UTC, datetime, timedelta

import git

from ..docker_tags import COMMIT_TAG_PREFIX_PATTERN, short_tag
from ..ndla_utils import info_message
from .deploy_notices import CommitNotFoundError, MonorepoHistory
from .images import deployed_at, image_tag

BRANCH_BUILD_PROTECTION = timedelta(days=4)

_MAIN_BRANCH_TAGS = ("main", "master")


def _resolve_tag(history: MonorepoHistory, tag: str) -> git.Commit | None:
    match = COMMIT_TAG_PREFIX_PATTERN.match(tag)
    if match is None:
        return None
    try:
        return history.resolve(match.group())
    except CommitNotFoundError:
        return None


def fast_forward_blocker(
    current_image: str,
    new_tag: str,
    change_cause: str | None,
    now: datetime | None = None,
) -> str | None:
    """Return why deploying `new_tag` over `current_image` isn't a fast-forward, or None if it can be deployed.

    Builds from other branches stop blocking once they have been deployed for `BRANCH_BUILD_PROTECTION`.
    Raises DeployNoticeLookupError if the history of the monorepo can't be read.
    """
    current_tag = image_tag(current_image)
    if current_tag in _MAIN_BRANCH_TAGS:
        return None

    history = MonorepoHistory.open()
    new = history.resolve(new_tag)
    current = _resolve_tag(history, current_tag)

    if current is not None:
        if history.repo.is_ancestor(current, new):
            return None
        if history.repo.is_ancestor(new, current):
            return f"{short_tag(current_tag)} is running, which already includes {short_tag(new_tag)}"

    reason = f"{short_tag(current_tag)} is running, and {short_tag(new_tag)} doesn't include it"
    deployed = deployed_at(change_cause, current_image)
    if deployed is None:
        return reason

    expires = deployed + BRANCH_BUILD_PROTECTION
    if (now or datetime.now(UTC)) >= expires:
        info_message(
            f"Replacing {short_tag(current_tag)}, since it was deployed more than {BRANCH_BUILD_PROTECTION.days} days ago."
        )
        return None
    return f"{reason}. It is protected until {expires:%Y-%m-%d %H:%M} UTC"
