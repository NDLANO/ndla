import re

import pytest

from pyshare.dev.session import (
    FIRST_REVERSE_PORT,
    MAX_NAME_LENGTH,
    create_session,
    parse_targets,
    resource_name,
)


def _no_free_port() -> int:
    raise AssertionError("every target has a port")


def test_parse_targets_assigns_a_reverse_port_per_component() -> None:
    targets = parse_targets(["draft-api:30022", "article-api:30002"], _no_free_port)
    assert [(t.component, t.local_port, t.reverse_port) for t in targets] == [
        ("draft-api", 30022, FIRST_REVERSE_PORT),
        ("article-api", 30002, FIRST_REVERSE_PORT + 1),
    ]


def test_ports_are_optional() -> None:
    ports = iter([41000, 41001])
    targets = parse_targets(
        ["article-api", "graphql-api", "draft-api", "audio-api:30014"],
        lambda: next(ports),
    )
    assert [(t.component, t.local_port) for t in targets] == [
        ("article-api", 41000),
        ("graphql-api", 4000),
        ("draft-api", 41001),
        ("audio-api", 30014),
    ]


@pytest.mark.parametrize(
    "value", ["draft-api:", ":30022", "draft-api:abc", "draft-api:70000"]
)
def test_parse_targets_rejects_invalid_values(value: str) -> None:
    with pytest.raises(ValueError):
        parse_targets([value], _no_free_port)


def test_parse_targets_rejects_duplicate_components() -> None:
    with pytest.raises(ValueError, match="draft-api"):
        parse_targets(["draft-api:30022", "draft-api:30023"], _no_free_port)


def test_resource_names_are_short_dns_labels() -> None:
    name = resource_name("dev", "Jonas.Natten", "a" * 80)
    assert len(name) <= MAX_NAME_LENGTH
    assert re.fullmatch(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?", name)


def test_create_session_names_resources_after_the_components() -> None:
    session = create_session(
        "Jonas.Natten",
        parse_targets(["draft-api:30022", "article-api:30002"], _no_free_port),
    )
    assert session.name == "dev-draft-api-article-api"
    assert session.user == "jonas-natten"
    assert session.selector() == {
        "app.kubernetes.io/name": "ndla-dev-tunnel",
        "ndla.no/dev-session": "dev-draft-api-article-api",
    }
