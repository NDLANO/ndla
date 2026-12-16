from .. import ndla_settings as settings
from ..docker_tags import COMMIT_HASH_PATTERN, COMMIT_TAG_PATTERN
from ..ecr import ECR
from ..ndla_utils import fail_with_message, info_message
from .deploy_notices import DeployNoticeLookupError, MonorepoHistory


def _full_hash(commit: str) -> str | None:
    if len(commit) == 40:
        return commit
    try:
        return MonorepoHistory.open().resolve(commit).hexsha
    except DeployNoticeLookupError:
        return None


def _matching_tags(ecr: ECR, component: str, commit: str) -> list[str]:
    repository = f"ndla/{component}"
    full_hash = _full_hash(commit)
    if full_hash:
        for tag in (full_hash, full_hash[:7]):
            if ecr.get_image_by_tag(repository, [tag]):
                return [tag]
        return []

    info_message(
        f"Could not find a single commit matching {commit} in the local checkout, "
        f"searching all images of {component}. This takes a while."
    )
    return sorted(
        tag
        for tag in ecr.get_tags(repository)
        if COMMIT_TAG_PATTERN.fullmatch(tag)
        and (tag.startswith(commit) or commit.startswith(tag))
    )


def expand_commit_tag(component: str, tag: str | None) -> str | None:
    """Turn a commit hash, which can be abbreviated, into the tag of the component's image in ECR.

    Anything that isn't a commit hash is returned as it is.
    """
    if (
        not tag
        or not COMMIT_HASH_PATTERN.fullmatch(tag)
        or component == "all"
        or component in settings.custom_components
    ):
        return tag

    with ECR() as ecr:
        matches = _matching_tags(ecr, component, tag)
    if not matches:
        fail_with_message(f"No image of {component} is released from commit {tag}")
    if len(matches) > 1:
        fail_with_message(
            f"Commit {tag} matches several images of {component}, use the full hash: {', '.join(matches)}"
        )
    return matches[0]
