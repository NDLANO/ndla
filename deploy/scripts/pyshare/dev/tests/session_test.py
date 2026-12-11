import re

import pytest

from pyshare.dev.session import (
    FIRST_REVERSE_PORT,
    MAX_NAME_LENGTH,
    create_session,
    parse_targets,
    resource_name,
)


def test_parse_targets_assigns_a_reverse_port_per_component() -> None:
    targets = parse_targets(["draft-api:30022", "article-api:30002"])
    assert [(t.component, t.local_port, t.reverse_port) for t in targets] == [
        ("draft-api", 30022, FIRST_REVERSE_PORT),
        ("article-api", 30002, FIRST_REVERSE_PORT + 1),
    ]


@pytest.mark.parametrize(
    "value", ["draft-api", "draft-api:", ":30022", "draft-api:abc", "draft-api:70000"]
)
def test_parse_targets_rejects_invalid_values(value: str) -> None:
    with pytest.raises(ValueError):
        parse_targets([value])


def test_parse_targets_rejects_duplicate_components() -> None:
    with pytest.raises(ValueError, match="draft-api"):
        parse_targets(["draft-api:30022", "draft-api:30023"])


def test_resource_names_are_short_dns_labels() -> None:
    name = resource_name("dev", "Jonas.Natten", "a" * 80)
    assert len(name) <= MAX_NAME_LENGTH
    assert re.fullmatch(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?", name)


def test_create_session_names_resources_after_the_components() -> None:
    session = create_session(
        "Jonas.Natten", parse_targets(["draft-api:30022", "article-api:30002"])
    )
    assert session.name == "dev-draft-api-article-api"
    assert session.user == "jonas-natten"
    assert session.selector() == {
        "app.kubernetes.io/name": "ndla-dev-tunnel",
        "ndla.no/dev-session": "dev-draft-api-article-api",
    }
