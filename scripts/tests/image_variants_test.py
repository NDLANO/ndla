from typing import Any, Dict, cast

from pyshare.componentinfo import ComponentInfo
from pyshare.image_variants import (
    ENABLED_ENV_KEY,
    MODE_ENV_KEY,
    _build_job_manifest,
    _normalize_mode,
)
from pyshare.kubectl import Kubectl


class FakeKubectl(Kubectl):
    def __init__(self, deployment: Dict[str, Any]):
        super().__init__("test")
        self.deployment = deployment

    def get_deployment(self, name: str, namespace: str | None = None) -> Dict[Any, Any]:
        return self.deployment


def _deployment() -> Dict[str, Any]:
    return {
        "spec": {
            "template": {
                "metadata": {
                    "labels": {"app": "image-api"},
                    "annotations": {"some": "annotation"},
                },
                "spec": {
                    "restartPolicy": "Always",
                    "serviceAccountName": "image-api",
                    "containers": [
                        {
                            "name": "image-api",
                            "image": "ecr.example.com/ndla/image-api:1.2.3",
                            "env": [
                                {"name": "NDLA_ENVIRONMENT", "value": "test"},
                                {"name": MODE_ENV_KEY, "value": "ReplaceAll"},
                            ],
                            "livenessProbe": {"httpGet": {"path": "/health"}},
                            "readinessProbe": {"httpGet": {"path": "/health"}},
                            "lifecycle": {"preStop": {"exec": {"command": ["sleep"]}}},
                        }
                    ],
                },
            }
        }
    }


def _container(manifest: Dict[str, Any]) -> Dict[str, Any]:
    containers = manifest["spec"]["template"]["spec"]["containers"]
    return cast(Dict[str, Any], containers[0])


def test_normalize_mode_is_case_insensitive() -> None:
    assert _normalize_mode("missingonly") == "MissingOnly"
    assert _normalize_mode("REPLACEALL") == "ReplaceAll"
    assert _normalize_mode("nonsense") == "nonsense"


def test_job_manifest_sets_standalone_variant_generation_env() -> None:
    kubectl = FakeKubectl(_deployment())
    component_info = ComponentInfo("test", "image-api", None)

    manifest = _build_job_manifest(kubectl, component_info, "job-name", "MissingOnly")

    env = {e["name"]: e["value"] for e in _container(manifest)["env"]}
    assert env[ENABLED_ENV_KEY] == "true"
    assert env[MODE_ENV_KEY] == "MissingOnly"
    assert env["NDLA_ENVIRONMENT"] == "test"


def test_job_manifest_is_a_one_shot_job_without_probes() -> None:
    kubectl = FakeKubectl(_deployment())
    component_info = ComponentInfo("test", "image-api", None)

    manifest = _build_job_manifest(kubectl, component_info, "job-name", "MissingOnly")

    assert manifest["apiVersion"] == "batch/v1"
    assert manifest["kind"] == "Job"
    assert manifest["spec"]["backoffLimit"] == 0
    assert manifest["spec"]["ttlSecondsAfterFinished"] == 31536000
    assert manifest["spec"]["template"]["spec"]["restartPolicy"] == "Never"

    container = _container(manifest)
    assert "livenessProbe" not in container
    assert "readinessProbe" not in container
    assert "lifecycle" not in container


def test_job_manifest_does_not_reuse_deployment_pod_labels() -> None:
    kubectl = FakeKubectl(_deployment())
    component_info = ComponentInfo("test", "image-api", None)

    manifest = _build_job_manifest(kubectl, component_info, "job-name", "MissingOnly")

    labels = manifest["spec"]["template"]["metadata"]["labels"]
    assert labels == {"app": "job-name", "ndla-job": "image-variant-generation"}
    assert manifest["spec"]["template"]["metadata"]["annotations"] == {
        "some": "annotation"
    }


def test_job_manifest_keeps_deployed_image_unless_version_requested() -> None:
    component_info = ComponentInfo("test", "image-api", None)
    manifest = _build_job_manifest(
        FakeKubectl(_deployment()), component_info, "job-name", "MissingOnly"
    )
    assert _container(manifest)["image"] == "ecr.example.com/ndla/image-api:1.2.3"

    versioned = ComponentInfo("test", "image-api", "4.5.6")
    manifest = _build_job_manifest(
        FakeKubectl(_deployment()), versioned, "job-name", "MissingOnly"
    )
    assert _container(manifest)["image"] == "ecr.example.com/ndla/image-api:4.5.6"
