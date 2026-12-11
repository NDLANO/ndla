import itertools

from pyshare.dev.local_env import ForwardPlanner, local_env, render_env_file


def _planner() -> ForwardPlanner:
    ports = itertools.count(40000)
    return ForwardPlanner(lambda: next(ports))


def _cluster_env() -> dict[str, str]:
    return {
        "META_SERVER": "draft.rds.amazonaws.com",
        "META_PORT": "5432",
        "META_PASSWORD": "secret",
        "SEARCH_SERVER": "http://eck-shared-test.elasticsearch.svc.cluster.local:9200",
        "ARTICLE_API_HOST": "article-api.default.svc.cluster.local",
        "TAXONOMY_API_HOST": "taxonomy-api.default.svc.cluster.local",
        "DRAFT_API_HOST": "draft-api.default.svc.cluster.local",
        "API_GATEWAY_HOST": "kgateway-internal.kgateway-system.svc.cluster.local",
        "NDLA_ENVIRONMENT": "test",
        "JAVA_OPTS": "-Xmx4g",
        "OTEL_SERVICE_NAME": "draft-api",
        "NDLA_IS_KUBERNETES": "true",
        "NODE_OPTIONS": "--max-old-space-size-percentage=75",
    }


def test_cluster_hosts_are_rewritten_to_forwards() -> None:
    planner = _planner()
    env = local_env(_cluster_env(), 30022, {"draft-api": 30022}, planner)

    forwards = {f.remote_host: f for f in planner.forwards}
    assert env["META_SERVER"] == "localhost"
    assert env["META_PORT"] == str(forwards["draft.rds.amazonaws.com"].local_port)
    search = forwards["eck-shared-test.elasticsearch.svc.cluster.local"]
    assert env["SEARCH_SERVER"] == f"http://localhost:{search.local_port}"
    article = forwards["article-api.default.svc.cluster.local"]
    assert (article.remote_port, env["ARTICLE_API_HOST"]) == (
        80,
        f"localhost:{article.local_port}",
    )
    assert "kgateway-internal.kgateway-system.svc.cluster.local" in forwards
    assert env["META_PASSWORD"] == "secret"
    assert env["NDLA_ENVIRONMENT"] == "test"


def test_other_local_components_are_used_directly() -> None:
    planner = _planner()
    env = local_env(
        _cluster_env(), 30022, {"draft-api": 30022, "article-api": 30002}, planner
    )
    assert env["ARTICLE_API_HOST"] == "localhost:30002"
    assert env["DRAFT_API_HOST"] == "localhost:30022"
    remote_hosts = {f.remote_host for f in planner.forwards}
    assert "article-api.default.svc.cluster.local" not in remote_hosts


def test_cluster_only_settings_are_dropped_and_the_port_set() -> None:
    env = local_env(_cluster_env(), 30022, {}, _planner())
    assert "JAVA_OPTS" not in env
    assert "OTEL_SERVICE_NAME" not in env
    assert "NDLA_IS_KUBERNETES" not in env
    assert "NODE_OPTIONS" not in env
    assert env["APPLICATION_PORT"] == env["PORT"] == "30022"


def test_components_in_a_session_share_forwards() -> None:
    planner = _planner()
    local_env(_cluster_env(), 30022, {}, planner)
    count = len(planner.forwards)
    local_env(_cluster_env(), 30002, {}, planner)
    assert len(planner.forwards) == count


def test_env_file_quotes_values_for_the_shell() -> None:
    rendered = render_env_file({"B": "it's", "A": "two\nlines"})
    assert rendered == "A='two\nlines'\nB='it'\\''s'\n"
