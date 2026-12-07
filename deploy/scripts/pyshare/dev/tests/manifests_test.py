from typing import Any

import pytest

from pyshare.dev.manifests import (
    HTTP_METHODS,
    Manifest,
    RouteSource,
    job,
    route_source,
    session_children,
)
from pyshare.dev.session import Session, create_session, parse_targets


def _edge_route() -> Manifest:
    return {
        "metadata": {"name": "draft-api-anon-kgateway"},
        "spec": {
            "parentRefs": [
                {
                    "group": "gateway.networking.k8s.io",
                    "kind": "Gateway",
                    "name": "kgateway-edge-v2",
                    "namespace": "kgateway-system",
                    "sectionName": "https",
                }
            ],
            "hostnames": ["api.test.ndla.no"],
            "rules": [
                {
                    "matches": [
                        {"path": {"type": "PathPrefix", "value": "/draft-api"}}
                    ],
                    "backendRefs": [
                        {"kind": "Service", "name": "draft-api", "port": 80}
                    ],
                }
            ],
        },
    }


def _internal_route() -> Manifest:
    return {
        "metadata": {"name": "draft-api-internal-kgateway"},
        "spec": {
            "parentRefs": [
                {
                    "group": "gateway.networking.k8s.io",
                    "kind": "Gateway",
                    "name": "kgateway-internal",
                    "namespace": "kgateway-system",
                    "sectionName": "http",
                }
            ],
            "rules": [
                {
                    "matches": [
                        {"path": {"type": "PathPrefix", "value": "/draft-api"}}
                    ],
                    "backendRefs": [
                        {"kind": "Service", "name": "draft-api", "port": 80}
                    ],
                }
            ],
        },
    }


def _session() -> Session:
    return create_session("jonas", parse_targets(["draft-api:30022"]))


def _sources() -> dict[str, list[RouteSource]]:
    return {
        "draft-api": [
            route_source("edge", _edge_route()),
            route_source("internal", _internal_route()),
        ]
    }


def _by_kind(manifests: list[Manifest], kind: str) -> list[Manifest]:
    return [m for m in manifests if m["kind"] == kind]


def test_route_source_copies_gateway_hostnames_and_paths() -> None:
    source = route_source("edge", _edge_route())
    assert source.paths == [{"type": "PathPrefix", "value": "/draft-api"}]
    assert source.hostnames == ["api.test.ndla.no"]
    assert source.parent_refs[0]["name"] == "kgateway-edge-v2"


def test_route_source_needs_a_path() -> None:
    route = _edge_route()
    route["spec"]["rules"] = [{"matches": [{"headers": []}]}]
    with pytest.raises(ValueError):
        route_source("edge", route)


def test_a_route_per_gateway_with_a_match_per_method() -> None:
    children = session_children(_session(), "uid", _sources())
    edge, internal = _by_kind(children, "HTTPRoute")

    assert edge["metadata"]["name"] == "dev-draft-api-edge"
    assert edge["spec"]["hostnames"] == ["api.test.ndla.no"]
    assert internal["metadata"]["name"] == "dev-draft-api-internal"
    assert "hostnames" not in internal["spec"]
    assert internal["spec"]["parentRefs"][0]["name"] == "kgateway-internal"

    for route in (edge, internal):
        [rule] = route["spec"]["rules"]
        assert [match["method"] for match in rule["matches"]] == list(HTTP_METHODS)
        assert all(match["path"]["value"] == "/draft-api" for match in rule["matches"])
        assert all("headers" not in match for match in rule["matches"])
        assert rule["backendRefs"][0]["name"] == "dev-draft-api"


def test_children_are_owned_by_the_job() -> None:
    session = _session()
    children = session_children(session, "uid-1", _sources())
    assert {m["kind"] for m in children} == {"Service", "HTTPRoute"}
    for manifest in children:
        owners: list[dict[str, Any]] = manifest["metadata"]["ownerReferences"]
        assert owners == [
            {
                "apiVersion": "batch/v1",
                "kind": "Job",
                "name": session.name,
                "uid": "uid-1",
                "blockOwnerDeletion": False,
            }
        ]


def test_service_sends_traffic_to_the_reverse_port_of_the_session_pod() -> None:
    session = _session()
    [service] = _by_kind(session_children(session, "uid", _sources()), "Service")
    assert service["spec"]["selector"] == session.labels()
    assert service["spec"]["ports"][0]["targetPort"] == session.targets[0].reverse_port


def test_job_cleans_itself_up() -> None:
    manifest = job(_session(), "ssh-ed25519 AAA", "echo", 3600)
    spec = manifest["spec"]
    assert spec["ttlSecondsAfterFinished"] == 0
    assert spec["activeDeadlineSeconds"] == 3600
    assert spec["backoffLimit"] == 0
    container = spec["template"]["spec"]["containers"][0]
    assert "exec" in container["readinessProbe"]
    assert {"name": "AUTHORIZED_KEY", "value": "ssh-ed25519 AAA"} in container["env"]
