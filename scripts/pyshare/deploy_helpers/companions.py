from dataclasses import dataclass
from typing import Literal, Tuple


@dataclass(frozen=True)
class CompanionResource:
    """Describe workloads that should share the deployed image."""

    kind: Literal["deployment", "cronjob"]
    name: str
    container_name: str | None = None
    namespace: str | None = None


COMPANION_RESOURCES: dict[str, Tuple[CompanionResource, ...]] = {
    "image-api": (CompanionResource(kind="deployment", name="image-api-raw"),),
    "search-api": (CompanionResource(kind="cronjob", name="search-api-index-job"),),
}


def get_companions(component_name: str) -> Tuple[CompanionResource, ...]:
    """Return companion resources configured for a component."""
    return COMPANION_RESOURCES.get(component_name, ())
