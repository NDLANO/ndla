import copy
import json
from typing import Any

from .session import (
    COMPONENTS_ANNOTATION,
    JOB_ANNOTATION,
    RESTORE_ANNOTATION,
    SERVICE_ACCOUNT,
    Session,
    Target,
)

type Manifest = dict[str, Any]
type JsonPatch = list[dict[str, Any]]

TUNNEL_IMAGE = "alpine:3"
IDLE_SECONDS = 30
FIRST_CONNECT_SECONDS = 180
READY_FILE = "/run/tunnel-ready"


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
                "metadata": {
                    "labels": session.labels(),
                    "annotations": {"karpenter.sh/do-not-disrupt": "true"},
                },
                "spec": {
                    "restartPolicy": "Never",
                    "terminationGracePeriodSeconds": 10,
                    "serviceAccountName": SERVICE_ACCOUNT,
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
                                {"name": "JOB_NAME", "value": session.name},
                                {
                                    "name": "SERVICES",
                                    "value": " ".join(session.components),
                                },
                                {
                                    "name": "NAMESPACE",
                                    "valueFrom": {
                                        "fieldRef": {"fieldPath": "metadata.namespace"}
                                    },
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


def _pointer(*parts: str) -> str:
    return "".join("/" + part.replace("~", "~0").replace("/", "~1") for part in parts)


def service_patches(
    service: Manifest, session: Session, target: Target
) -> tuple[JsonPatch, JsonPatch]:
    """JSON patches that point the component's Service at the session's tunnel pod, and back again.

    The redirect only applies to the Service as it was read, and the restore only while this session still
    holds it, so neither can overwrite someone else's change.
    """
    metadata = service["metadata"]
    spec = service["spec"]
    annotations: dict[str, str] = metadata.get("annotations") or {}
    if JOB_ANNOTATION in annotations:
        raise ValueError(
            f"Service {metadata['name']} is already pointed at {annotations[JOB_ANNOTATION]}"
        )
    if not spec.get("selector"):
        raise ValueError(
            f"Service {metadata['name']} has no selector to point elsewhere"
        )

    restore: JsonPatch = [
        {
            "op": "test",
            "path": _pointer("metadata", "annotations", JOB_ANNOTATION),
            "value": session.name,
        },
        {"op": "replace", "path": "/spec/selector", "value": spec["selector"]},
        {"op": "replace", "path": "/spec/ports", "value": spec["ports"]},
        {"op": "remove", "path": _pointer("metadata", "annotations", JOB_ANNOTATION)},
        {
            "op": "remove",
            "path": _pointer("metadata", "annotations", RESTORE_ANNOTATION),
        },
    ]

    ports = copy.deepcopy(spec["ports"])
    for port in ports:
        port["targetPort"] = target.reverse_port
    redirect: JsonPatch = [
        {
            "op": "test",
            "path": "/metadata/resourceVersion",
            "value": metadata["resourceVersion"],
        }
    ]
    if "annotations" not in metadata:
        redirect.append({"op": "add", "path": "/metadata/annotations", "value": {}})
    redirect += [
        {
            "op": "add",
            "path": _pointer("metadata", "annotations", JOB_ANNOTATION),
            "value": session.name,
        },
        {
            "op": "add",
            "path": _pointer("metadata", "annotations", RESTORE_ANNOTATION),
            "value": json.dumps(restore, separators=(",", ":")),
        },
        {"op": "replace", "path": "/spec/selector", "value": session.selector()},
        {"op": "replace", "path": "/spec/ports", "value": ports},
    ]
    return redirect, restore
