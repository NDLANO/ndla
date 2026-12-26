from typing import Any, Self
from unittest.mock import Mock

import pytest
from pyshare.componentinfo import ComponentInfo
from pyshare.index.subcommands import build

PORTS = {
    "article-api": 30002,
    "audio-api": 30014,
    "concept-api": 30018,
    "draft-api": 30022,
    "image-api": 30001,
    "learningpath-api": 30008,
    "search-api": 30021,
}


def _deployment(name: str) -> dict[str, Any]:
    container = {"name": name, "image": f"ndla/{name}:SNAPSHOT"}
    return {
        "metadata": {"name": name},
        "spec": {"template": {"spec": {"containers": [container]}}},
    }


class Cluster:
    """Records what the index command does to a cluster with the given deployments."""

    def __init__(self, *deployments: str):
        self.kubectl = Mock()
        self.kubectl.list_deployments.return_value = [
            _deployment(name) for name in deployments
        ]
        self.kubectl.get_deployment.side_effect = lambda name, **_: _deployment(name)
        self.built: list[str] = []
        self.indexed: list[tuple[str, int, int]] = []
        self.failing_ports: set[int] = set()

    @property
    def pods(self) -> list[dict[str, Any]]:
        return [call.args[0] for call in self.kubectl.apply.call_args_list]

    def pod_env(self) -> dict[str, str]:
        [pod] = self.pods
        [container] = pod["spec"]["containers"]
        return {env["name"]: env["value"] for env in container.get("env", [])}


def _install(monkeypatch: pytest.MonkeyPatch, cluster: Cluster) -> Cluster:
    class FakeClient:
        tunnel: None = None

        def __init__(self, env: str, pod: str, local_port: int, dest_port: int = 80):
            self.call = (pod, local_port, dest_port)

        def __enter__(self) -> Self:
            return self

        def __exit__(self, *_: object) -> None:
            pass

        def index(self, *_: object) -> Mock:
            cluster.indexed.append(self.call)
            failed = self.call[1] in cluster.failing_ports
            return Mock(status_code=500 if failed else 200, text="")

    config = Mock(
        yaml_content={
            "services": {name: {"ports": [f"{p}:80"]} for name, p in PORTS.items()}
        }
    )
    monkeypatch.setattr(build, "Kubectl", lambda _: cluster.kubectl)
    monkeypatch.setattr(build, "InternApiIndexClient", FakeClient)
    monkeypatch.setattr(build, "local_docker_config_file", config)
    monkeypatch.setattr(build, "preload_k3d_image", Mock())
    monkeypatch.setattr(
        build,
        "build_snapshot_component",
        lambda component: cluster.built.append(component.component_name),
    )
    return cluster


def _index(
    component: str, spawn: bool = True, selected_index: str | None = None
) -> None:
    build._index(
        ComponentInfo("k3d-ndlalocal", component, None),
        spawn_new_instance=spawn,
        get_version_from_env=True,
        delete=False,
        search_server=None,
        num_shards=None,
        selected_index=selected_index,
    )


def test_api_with_its_own_deployment_is_indexed_in_a_copy_of_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cluster = _install(monkeypatch, Cluster("article-api", "draft-api"))

    _index("article-api")

    [pod] = cluster.pods
    assert pod["metadata"]["name"].startswith("tmp-article-api-indexjob-")
    assert cluster.built == ["article-api"]
    assert "MONOLITH_APPS" not in cluster.pod_env()
    assert cluster.indexed == [(pod["metadata"]["name"], 30002, 80)]
    cluster.kubectl.delete.assert_called_once_with(pod)


def test_api_in_the_monolith_is_indexed_in_a_monolith_with_only_that_api(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cluster = _install(monkeypatch, Cluster("monolith", "graphql-api"))

    _index("article-api")

    [pod] = cluster.pods
    assert pod["metadata"]["name"].startswith("tmp-monolith-indexjob-")
    assert cluster.built == ["monolith"]
    assert cluster.pod_env()["MONOLITH_APPS"] == "article-api"
    assert cluster.indexed == [(pod["metadata"]["name"], 30002, 30002)]
    cluster.kubectl.delete.assert_called_once_with(pod)


def test_the_monolith_is_indexed_api_by_api_in_one_pod(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cluster = _install(monkeypatch, Cluster("monolith"))

    _index("monolith")

    [pod] = cluster.pods
    name = pod["metadata"]["name"]
    assert set(cluster.pod_env()["MONOLITH_APPS"].split(",")) == set(PORTS)
    assert sorted(cluster.indexed) == sorted((name, p, p) for p in PORTS.values())
    cluster.kubectl.delete.assert_called_once_with(pod)


def test_existing_container_indexes_through_the_running_monolith(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cluster = _install(monkeypatch, Cluster("monolith"))

    _index("search-api", spawn=False)

    assert cluster.pods == []
    assert cluster.indexed == [("monolith", 30021, 30021)]


def test_an_api_that_fails_does_not_stop_the_others_or_leave_the_pod_behind(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cluster = _install(monkeypatch, Cluster("monolith"))
    cluster.failing_ports = {PORTS["article-api"]}

    _index("monolith")

    assert len(cluster.indexed) == len(PORTS)
    cluster.kubectl.delete.assert_called_once()


def test_a_selected_index_needs_a_specific_api(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    cluster = _install(monkeypatch, Cluster("monolith"))

    with pytest.raises(SystemExit):
        _index("monolith", selected_index="articles")

    assert "--selected-index" in capsys.readouterr().out
    assert cluster.pods == []
    assert cluster.built == []
