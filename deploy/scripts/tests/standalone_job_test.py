import argparse
import subprocess
import time
from typing import Any, Dict, cast
from unittest.mock import MagicMock, Mock

import docker
import pytest

from pyshare import deploy, kubectl as kubectl_module, standalone_job
from pyshare.componentinfo import ComponentInfo
from pyshare.deploy_helpers import local
from pyshare.index.subcommands.build import _index_env, _index_resources
from pyshare.kubectl import Kubectl, Pods
from pyshare.standalone_job import build_job_manifest, docker_run_command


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
                                {
                                    "name": "SEARCH_SERVER",
                                    "valueFrom": {"secretKeyRef": {"name": "s"}},
                                },
                            ],
                            "resources": {
                                "limits": {"memory": "1Gi"},
                                "requests": {"cpu": "40m", "memory": "1Gi"},
                            },
                            "livenessProbe": {"httpGet": {"path": "/health"}},
                            "readinessProbe": {"httpGet": {"path": "/health"}},
                            "lifecycle": {"preStop": {"exec": {"command": ["sleep"]}}},
                        }
                    ],
                },
            }
        }
    }


def _manifest(
    tag: str | None = None, **kwargs: Any
) -> tuple[Dict[str, Any], Dict[str, Any]]:
    manifest = build_job_manifest(
        FakeKubectl(_deployment()),
        ComponentInfo("test", "image-api", tag),
        "job-name",
        "variant-generation",
        **kwargs,
    )
    containers = manifest["spec"]["template"]["spec"]["containers"]
    return manifest, cast(Dict[str, Any], containers[0])


def test_job_manifest_selects_standalone_job_and_sets_env() -> None:
    _, container = _manifest(
        env={"STANDALONE_VARIANT_GENERATION_MODE": "MissingOnly", "SEARCH_SERVER": "x"}
    )

    env = {e["name"]: e for e in container["env"]}
    assert env["STANDALONE_JOB"]["value"] == "variant-generation"
    assert env["OTEL_SERVICE_NAME"]["value"] == "image-api-variant-generation-job"
    assert env["STANDALONE_VARIANT_GENERATION_MODE"]["value"] == "MissingOnly"
    assert env["NDLA_ENVIRONMENT"]["value"] == "test"
    assert env["SEARCH_SERVER"] == {"name": "SEARCH_SERVER", "value": "x"}


def test_job_manifest_merges_resources() -> None:
    _, container = _manifest(resources={"limits": {"cpu": "3", "memory": "2Gi"}})

    assert container["resources"] == {
        "limits": {"cpu": "3", "memory": "2Gi"},
        "requests": {"cpu": "40m", "memory": "1Gi"},
    }


def test_job_manifest_is_a_one_shot_job_without_probes() -> None:
    manifest, container = _manifest(ttl_seconds_after_finished=60)

    assert manifest["apiVersion"] == "batch/v1"
    assert manifest["kind"] == "Job"
    assert manifest["spec"]["backoffLimit"] == 0
    assert manifest["spec"]["ttlSecondsAfterFinished"] == 60
    assert manifest["spec"]["template"]["spec"]["restartPolicy"] == "Never"
    assert "livenessProbe" not in container
    assert "readinessProbe" not in container
    assert "lifecycle" not in container


def test_job_manifest_does_not_reuse_deployment_pod_labels() -> None:
    manifest, _ = _manifest()

    labels = manifest["spec"]["template"]["metadata"]["labels"]
    assert labels == {"app": "job-name", "ndla-job": "image-api-variant-generation"}
    assert manifest["spec"]["template"]["metadata"]["annotations"] == {
        "some": "annotation"
    }


def test_job_manifest_keeps_deployed_image_unless_version_requested() -> None:
    _, container = _manifest()
    assert container["image"] == "ecr.example.com/ndla/image-api:1.2.3"

    _, container = _manifest("4.5.6")
    assert container["image"] == "ecr.example.com/ndla/image-api:4.5.6"


def test_docker_run_command_runs_service_with_standalone_job(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ComponentInfo, "all_compose_file", "all.yml")

    command = docker_run_command(
        ComponentInfo("local", "article-api", None),
        "article-api-index-abcde",
        "index",
        {"SEARCH_SERVER": "x"},
    )

    assert command == [
        "docker",
        "compose",
        "-f",
        "all.yml",
        "run",
        "--rm",
        "--no-deps",
        "--name",
        "article-api-index-abcde",
        "-e",
        "STANDALONE_JOB=index",
        "-e",
        "SEARCH_SERVER=x",
        "article-api",
    ]

    detached = docker_run_command(
        ComponentInfo("local", "article-api", None), "name", "index", detach=True
    )
    assert detached[4:7] == ["run", "--rm", "--detach"]


def _mock_jobs(monkeypatch: pytest.MonkeyPatch) -> Mock:
    monkeypatch.setattr(
        standalone_job, "Kubectl", lambda _env: FakeKubectl(_deployment())
    )
    monkeypatch.setattr(FakeKubectl, "apply", lambda self, manifest: True)
    clock = [0.0]
    monkeypatch.setattr(time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        time, "sleep", lambda seconds: clock.append(clock.pop() + seconds)
    )
    jobs = Mock()
    monkeypatch.setattr(standalone_job, "Jobs", lambda _env: jobs)
    return jobs


def _run_test_job() -> bool:
    return standalone_job.run_job(
        ComponentInfo("test", "image-api", None), "index", job_name="job-name"
    )


def test_run_job_reports_failed_job(monkeypatch: pytest.MonkeyPatch) -> None:
    jobs = _mock_jobs(monkeypatch)
    jobs.get_job.return_value = {"status": {"failed": 1}}

    assert _run_test_job() is False
    jobs.follow_logs.assert_called_once_with("job-name", namespace="default")


def test_run_job_waits_for_job_when_log_stream_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    jobs = _mock_jobs(monkeypatch)
    jobs.follow_logs.side_effect = subprocess.CalledProcessError(1, "kubectl")
    running = {"status": {"active": 1}}
    jobs.get_job.side_effect = [running] * 1000 + [{"status": {"succeeded": 1}}]

    assert _run_test_job() is True
    assert jobs.get_job.call_count == 1001


def test_run_job_fails_when_job_status_is_unreadable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    jobs = _mock_jobs(monkeypatch)
    jobs.get_job.side_effect = subprocess.CalledProcessError(1, "kubectl")

    assert _run_test_job() is False
    assert jobs.get_job.call_count == standalone_job.MAX_JOB_STATUS_ERRORS


def test_run_job_tolerates_transient_job_status_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    jobs = _mock_jobs(monkeypatch)
    error = subprocess.CalledProcessError(1, "kubectl")
    jobs.get_job.side_effect = [error] * (standalone_job.MAX_JOB_STATUS_ERRORS - 1) + [
        {"status": {"active": 1}},
        *[error] * (standalone_job.MAX_JOB_STATUS_ERRORS - 1),
        {"status": {"succeeded": 1}},
    ]

    assert _run_test_job() is True


def test_pull_docker_image_tags_image_for_docker_compose(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cli = Mock()
    monkeypatch.setattr(docker, "from_env", lambda **_kwargs: cli)
    monkeypatch.setattr(local, "ECR", MagicMock())
    monkeypatch.setattr(local, "resolve_platform_digest", lambda *_args: "sha256:abc")
    monkeypatch.setattr(local, "b64decode", lambda _token: b"user:password")

    local.pull_docker_image("article-api", "1.2.3")

    tags = [c.args[0] for c in cli.images.pull.return_value.tag.call_args_list]
    assert tags == [
        local.get_remote_image_name("article-api", "1.2.3"),
        "ndla/article-api:1.2.3",
    ]


def test_index_resources() -> None:
    assert _index_resources(ComponentInfo("k3d-ndlalocal", "search-api", None)) == {}
    assert _index_resources(ComponentInfo("test", "article-api", None)) == {
        "limits": {"cpu": "3"}
    }
    assert _index_resources(ComponentInfo("test", "search-api", None)) == {
        "limits": {"cpu": "3", "memory": "13Gi"},
        "requests": {"memory": "13Gi"},
    }


def test_index_env_sets_legacy_flag_for_search_api() -> None:
    assert _index_env("article-api", None) == {}
    assert _index_env("search-api", "http://search") == {
        "SEARCH_SERVER": "http://search",
        "STANDALONE_INDEXING_ENABLED": "true",
    }


def test_deploy_updates_labeled_companion_cronjobs() -> None:
    deploy_cmd = deploy.Deploy(argparse.Namespace())
    kubectl = Mock()
    kubectl.get_cronjob_names.return_value = ["article-api-index-job"]
    kubectl.get_cronjob.return_value = {
        "spec": {
            "jobTemplate": {
                "spec": {
                    "template": {
                        "spec": {
                            "containers": [
                                {
                                    "name": "article-api-index-job",
                                    "image": "ecr.example.com/ndla/article-api:1.0.0",
                                }
                            ]
                        }
                    }
                }
            }
        }
    }
    deploy_cmd.kubectl = kubectl

    deploy_cmd._deploy_companions(
        ComponentInfo("test", "article-api", None),
        "ecr.example.com/ndla/article-api:1.2.3",
    )

    kubectl.get_cronjob_names.assert_called_once_with(
        "companion_of=article-api", namespace="default"
    )
    kubectl.set_cronjob_image.assert_called_once_with(
        "article-api-index-job",
        "article-api-index-job",
        "ecr.example.com/ndla/article-api:1.2.3",
        namespace="default",
    )


def test_pods_marks_pods_run_by_jobs(monkeypatch: pytest.MonkeyPatch) -> None:
    items = [
        {"metadata": {"name": "a", "ownerReferences": [{"kind": "Job"}]}},
        {"metadata": {"name": "b", "ownerReferences": [{"kind": "ReplicaSet"}]}},
        {"metadata": {"name": "c"}},
    ]
    monkeypatch.setattr(Pods, "_execute_command", lambda self, *args, **kwargs: None)
    monkeypatch.setattr(
        kubectl_module, "stdout_to_json_dict", lambda _p: {"items": items}
    )

    pods = cast(list[Dict[str, Any]], Pods("test").get())

    assert [pod["job"] for pod in pods] == [True, False, False]


def test_port_forward_prefers_ready_pods_not_run_by_jobs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pods = [
        {"name": "article-api-index-abcde-fghij", "ready": True, "job": True},
        {"name": "article-api-index-job-123-abcde", "ready": False, "job": True},
        {"name": "article-api-m7d9f-xyz", "ready": False, "job": False},
        {"name": "article-api-z7d9f-xyz", "ready": True, "job": False},
    ]
    monkeypatch.setattr(Pods, "get", lambda self, name=None: pods)

    def selected_pod() -> str:
        return Pods.PortForward("test", "article-api", 80).pod_name

    assert selected_pod() == "article-api-z7d9f-xyz"

    pods.pop()
    assert selected_pod() == "article-api-m7d9f-xyz"
