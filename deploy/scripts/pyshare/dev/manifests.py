import copy
from dataclasses import dataclass
from typing import Any

from .session import (
    COMPONENT_LABEL,
    COMPONENTS_ANNOTATION,
    Session,
    Target,
    resource_name,
)

type Manifest = dict[str, Any]

TUNNEL_IMAGE = "alpine:3"
IDLE_SECONDS = 90
FIRST_CONNECT_SECONDS = 180
READY_FILE = "/run/tunnel-ready"

GATEWAY_API_GROUP = "gateway.networking.k8s.io"
HTTP_METHODS = ("GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS")


@dataclass(frozen=True)
class RouteSource:
    """The gateway, hostnames and paths of one of the component's own routes."""

    gateway: str
    parent_refs: list[Manifest]
    hostnames: list[str]
    paths: list[Manifest]


def route_source(gateway: str, route: Manifest) -> RouteSource:
    spec = route.get("spec", {})
    paths: list[Manifest] = []
    for rule in spec.get("rules", []):
        for match in rule.get("matches", []):
            path = match.get("path")
            if path and path not in paths:
                paths.append(copy.deepcopy(path))
    if not paths:
        name = route.get("metadata", {}).get("name")
        raise ValueError(f"HTTPRoute {name} has no path matches to copy")
    return RouteSource(
        gateway=gateway,
        parent_refs=copy.deepcopy(spec.get("parentRefs", [])),
        hostnames=list(spec.get("hostnames", [])),
        paths=paths,
    )


def job(session: Session, public_key: str, script: str, max_seconds: int) -> Manifest:
    return {
        "apiVersion": "batch/v1",
        "kind": "Job",
        "metadata": {
            "name": session.name,
            "labels": session.labels(),
            "annotations": {COMPONENTS_ANNOTATION: ",".join(session.components)},
        },
        "spec": {
            "backoffLimit": 0,
            "ttlSecondsAfterFinished": 0,
            "activeDeadlineSeconds": max_seconds,
            "template": {
                "metadata": {"labels": session.labels()},
                "spec": {
                    "restartPolicy": "Never",
                    "terminationGracePeriodSeconds": 5,
                    "automountServiceAccountToken": False,
                    "containers": [
                        {
                            "name": "tunnel",
                            "image": TUNNEL_IMAGE,
                            "command": ["sh", "-c", script],
                            "env": [
                                {"name": "AUTHORIZED_KEY", "value": public_key},
                                {"name": "IDLE_SECONDS", "value": str(IDLE_SECONDS)},
                                {
                                    "name": "FIRST_CONNECT_SECONDS",
                                    "value": str(FIRST_CONNECT_SECONDS),
                                },
                            ],
                            "ports": [{"name": "ssh", "containerPort": 22}]
                            + [
                                {
                                    "name": f"tunnel-{index}",
                                    "containerPort": target.reverse_port,
                                }
                                for index, target in enumerate(session.targets)
                            ],
                            "readinessProbe": {
                                "exec": {"command": ["test", "-e", READY_FILE]},
                                "periodSeconds": 2,
                            },
                            "resources": {
                                "requests": {"cpu": "10m", "memory": "32Mi"},
                                "limits": {"memory": "128Mi"},
                            },
                        }
                    ],
                },
            },
        },
    }


def owner_reference(job_name: str, job_uid: str) -> Manifest:
    return {
        "apiVersion": "batch/v1",
        "kind": "Job",
        "name": job_name,
        "uid": job_uid,
        "blockOwnerDeletion": False,
    }


def _metadata(name: str, session: Session, target: Target, owner: Manifest) -> Manifest:
    return {
        "name": name,
        "labels": {**session.labels(), COMPONENT_LABEL: target.component},
        "ownerReferences": [copy.deepcopy(owner)],
    }


def service(session: Session, target: Target, owner: Manifest) -> Manifest:
    return {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": _metadata(session.resource_name(target), session, target, owner),
        "spec": {
            "selector": session.labels(),
            "ports": [
                {
                    "name": "http",
                    "port": 80,
                    "targetPort": target.reverse_port,
                    "protocol": "TCP",
                }
            ],
        },
    }


def http_route(
    session: Session, target: Target, source: RouteSource, owner: Manifest
) -> Manifest:
    # A match with a method outranks the component's own routes for the same path, which match on path and
    # at most headers. One match per method therefore takes over all of the component's traffic.
    spec: Manifest = {
        "parentRefs": copy.deepcopy(source.parent_refs),
        "rules": [
            {
                "matches": [
                    {"path": copy.deepcopy(path), "method": method}
                    for path in source.paths
                    for method in HTTP_METHODS
                ],
                "backendRefs": [
                    {
                        "group": "",
                        "kind": "Service",
                        "name": session.resource_name(target),
                        "port": 80,
                    }
                ],
            }
        ],
    }
    if source.hostnames:
        spec["hostnames"] = list(source.hostnames)
    name = resource_name(session.resource_name(target), source.gateway)
    return {
        "apiVersion": f"{GATEWAY_API_GROUP}/v1",
        "kind": "HTTPRoute",
        "metadata": _metadata(name, session, target, owner),
        "spec": spec,
    }


def session_children(
    session: Session, job_uid: str, sources: dict[str, list[RouteSource]]
) -> list[Manifest]:
    owner = owner_reference(session.name, job_uid)
    children: list[Manifest] = []
    for target in session.targets:
        children.append(service(session, target, owner))
        for source in sources[target.component]:
            children.append(http_route(session, target, source, owner))
    return children
