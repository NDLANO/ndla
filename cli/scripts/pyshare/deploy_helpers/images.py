import re
from datetime import UTC, datetime
from typing import Any, cast

from ..componentinfo import ComponentInfo
from ..ndla_utils import fail_with_message
from .local import get_remote_image_name

_CHANGE_CAUSE_RE = re.compile(r"^Deployed (?P<image>\S+) to \S+ at (?P<timestamp>\S+)$")


def build_change_cause(component_info: ComponentInfo, image: str) -> str:
    """Return a change-cause annotation string shared between resources."""
    timestamp = datetime.now(UTC).replace(microsecond=0, tzinfo=None).isoformat() + "Z"
    return f"Deployed {image} to {component_info.environment} at {timestamp}"


def deployed_at(change_cause: str | None, image: str) -> datetime | None:
    """Return when `image` was deployed, or None if the change-cause is missing or about another image."""
    match = _CHANGE_CAUSE_RE.match(change_cause or "")
    if match is None or match.group("image") != image:
        return None
    try:
        return datetime.fromisoformat(match.group("timestamp"))
    except ValueError:
        return None


def resolve_container_image(
    containers: list[Any],
    component_name: str,
    resource_label: str,
    container_hint: str | None = None,
) -> tuple[str, str]:
    """Pick the most relevant container from a pod template and return its name and image."""
    if not containers:
        fail_with_message(f"No containers found in {resource_label} {component_name}.")

    def _is_valid_container(entry: Any) -> bool:
        return bool(isinstance(entry, dict) and entry.get("image"))

    preferred_name = container_hint or component_name
    container = next(
        (
            c
            for c in containers
            if _is_valid_container(c) and c.get("name") == preferred_name
        ),
        None,
    )

    if container is None:
        container = next((c for c in containers if _is_valid_container(c)), None)

    if not isinstance(container, dict):
        fail_with_message(
            f"Unexpected container definition for {resource_label} {component_name}."
        )
    typed_container = cast(dict[str, Any], container)

    container_name = typed_container.get("name", preferred_name)
    image = typed_container.get("image")
    if not image:
        fail_with_message(
            f"Could not determine current image for {resource_label} {component_name}."
        )
    return str(container_name), str(image)


def extract_deployment_container_image(
    deployment: dict[str, Any],
    component_info: ComponentInfo,
    container_hint: str | None = None,
) -> tuple[str, str]:
    """Return the container name and image currently used by the deployment."""
    containers = (
        deployment.get("spec", {})
        .get("template", {})
        .get("spec", {})
        .get("containers", [])
    )
    return resolve_container_image(
        containers, component_info.component_name, "deployment", container_hint
    )


def extract_cronjob_container_image(
    cronjob: dict[str, Any],
    component_info: ComponentInfo,
    container_hint: str | None = None,
) -> tuple[str, str]:
    """Return container details from a CronJob job template."""
    containers = (
        cronjob.get("spec", {})
        .get("jobTemplate", {})
        .get("spec", {})
        .get("template", {})
        .get("spec", {})
        .get("containers", [])
    )
    return resolve_container_image(
        containers, component_info.component_name, "cronjob", container_hint
    )


def image_tag(image: str) -> str:
    """Return the tag of an image reference, or an empty string if it has none."""
    without_digest = image.split("@", 1)[0]
    if ":" not in without_digest:
        return ""
    return without_digest.rsplit(":", 1)[1]


def build_target_image(current_image: str, tag: str) -> str:
    """Replace tag or digest in the current image reference with a new tag."""
    if "@" in current_image:
        base = current_image.split("@", 1)[0]
    elif ":" in current_image:
        base = current_image.rsplit(":", 1)[0]
    else:
        base = current_image
    return f"{base}:{tag}"


def build_target_image_for_component(
    current_image: str, component_info: ComponentInfo
) -> str:
    """Resolve the desired image for a component, with k3d snapshot overrides."""
    if component_info.is_k3d_env() and component_info.is_ndla_component():
        if component_info.is_snapshot_tag():
            return f"ndla/{component_info.component_name}:{component_info.tag}"
        return get_remote_image_name(component_info.component_name, component_info.tag)
    return build_target_image(current_image, component_info.tag)
