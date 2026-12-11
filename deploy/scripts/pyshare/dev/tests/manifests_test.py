import copy
import json
from typing import Any

import pytest

from pyshare.dev.manifests import Manifest, job, service_patches
from pyshare.dev.session import (
    JOB_ANNOTATION,
    RESTORE_ANNOTATION,
    SERVICE_ACCOUNT,
    Session,
    create_session,
    parse_targets,
)


def _no_free_port() -> int:
    raise AssertionError("every target has a port")


class PatchTestFailed(Exception):
    pass


def _apply(document: Manifest, patch: list[dict[str, Any]]) -> Manifest:
    """Applies a JSON patch (RFC 6902) with the operations the tunnel uses, like the API server does."""
    result = copy.deepcopy(document)
    for operation in patch:
        *parents, last = [
            part.replace("~1", "/").replace("~0", "~")
            for part in operation["path"].split("/")[1:]
        ]
        target = result
        for part in parents:
            target = target[part]
        if operation["op"] == "test":
            if target.get(last) != operation["value"]:
                raise PatchTestFailed(operation["path"])
        elif operation["op"] in ("add", "replace"):
            if operation["op"] == "replace" and last not in target:
                raise KeyError(operation["path"])
            target[last] = copy.deepcopy(operation["value"])
        elif operation["op"] == "remove":
            del target[last]
    return result


def _service() -> Manifest:
    return {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {
            "name": "draft-api",
            "namespace": "default",
            "resourceVersion": "123",
            "labels": {"component": "draft-api"},
        },
        "spec": {
            "selector": {"component": "draft-api"},
            "ports": [
                {"name": "http", "port": 80, "protocol": "TCP", "targetPort": "http"}
            ],
        },
    }


def _session() -> Session:
    return create_session("jonas", parse_targets(["draft-api:30022"], _no_free_port))


def test_redirect_points_the_service_at_the_tunnel_pod_reverse_port() -> None:
    session = _session()
    redirect, _ = service_patches(_service(), session, session.targets[0])
    redirected = _apply(_service(), redirect)

    assert redirected["spec"]["selector"] == session.selector()
    assert redirected["spec"]["ports"] == [
        {
            "name": "http",
            "port": 80,
            "protocol": "TCP",
            "targetPort": session.targets[0].reverse_port,
        }
    ]
    assert redirected["metadata"]["annotations"][JOB_ANNOTATION] == session.name


def test_restore_puts_the_service_back_as_it_was() -> None:
    session = _session()
    redirect, restore = service_patches(_service(), session, session.targets[0])
    redirected = _apply(_service(), redirect)

    stored = json.loads(redirected["metadata"]["annotations"][RESTORE_ANNOTATION])
    assert stored == restore
    restored = _apply(redirected, restore)
    assert restored["spec"] == _service()["spec"]
    assert restored["metadata"]["annotations"] == {}


def test_restore_only_applies_while_the_session_holds_the_service() -> None:
    session = _session()
    redirect, restore = service_patches(_service(), session, session.targets[0])
    redirected = _apply(_service(), redirect)
    redirected["metadata"]["annotations"][JOB_ANNOTATION] = "dev-someone-else"
    with pytest.raises(PatchTestFailed):
        _apply(redirected, restore)


def test_redirect_only_applies_to_the_service_as_it_was_read() -> None:
    session = _session()
    redirect, _ = service_patches(_service(), session, session.targets[0])
    changed = copy.deepcopy(_service())
    changed["metadata"]["resourceVersion"] = "124"
    with pytest.raises(PatchTestFailed):
        _apply(changed, redirect)


def test_existing_annotations_are_kept() -> None:
    session = _session()
    service = _service()
    service["metadata"]["annotations"] = {"a/b": "c"}
    redirect, restore = service_patches(service, session, session.targets[0])
    restored = _apply(_apply(service, redirect), restore)
    assert restored["metadata"]["annotations"] == {"a/b": "c"}


def test_a_service_already_pointed_at_a_tunnel_is_refused() -> None:
    session = _session()
    service = _service()
    service["metadata"]["annotations"] = {JOB_ANNOTATION: "dev-draft-api"}
    with pytest.raises(ValueError, match="already pointed"):
        service_patches(service, session, session.targets[0])


def test_job_cleans_itself_up_and_can_restore_its_services() -> None:
    session = create_session(
        "jonas", parse_targets(["draft-api:30022", "article-api:30002"], _no_free_port)
    )
    manifest = job(session, "ssh-ed25519 AAA", "echo", 3600)
    spec = manifest["spec"]
    assert spec["ttlSecondsAfterFinished"] == 0
    assert spec["activeDeadlineSeconds"] == 3600
    assert spec["backoffLimit"] == 0
    pod = spec["template"]
    assert pod["metadata"]["labels"].items() >= session.selector().items()
    assert pod["spec"]["serviceAccountName"] == SERVICE_ACCOUNT
    container = pod["spec"]["containers"][0]
    env = {item["name"]: item.get("value") for item in container["env"]}
    assert env["AUTHORIZED_KEY"] == "ssh-ed25519 AAA"
    assert env["JOB_NAME"] == session.name
    assert env["SERVICES"] == "draft-api article-api"
