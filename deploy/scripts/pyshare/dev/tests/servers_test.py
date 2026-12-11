import os
import signal
import time
from pathlib import Path

import pytest

from pyshare.dev.servers import (
    FRONTEND,
    Server,
    build_command,
    find_repo_root,
    frontend_env,
    frontend_recipe,
    recipe,
)


def _checkout(tmp_path: Path) -> Path:
    (tmp_path / "backend" / "article-api").mkdir(parents=True)
    (tmp_path / "backend" / "draft-api").mkdir(parents=True)
    for app in ("graphql-api", FRONTEND):
        (tmp_path / "frontend" / app).mkdir(parents=True)
        (tmp_path / "frontend" / app / "package.json").write_text("{}")
    return tmp_path


def test_scala_apis_run_their_launcher_and_are_built_together(tmp_path: Path) -> None:
    source = _checkout(tmp_path)
    recipes = [recipe(source, c) for c in ("article-api", "graphql-api", "draft-api")]

    article, graphql, _ = recipes
    assert article.cwd == source / "backend"
    assert article.command == [
        str(source / "backend/out/article-api/launcher.dest/run")
    ]
    assert graphql.cwd == source / "frontend/graphql-api"
    assert graphql.command == ["pnpm", "dev"]
    assert build_command(recipes) == [
        "./mill",
        "--no-build-lock",
        "article-api.launcher",
        "draft-api.launcher",
    ]
    assert build_command([graphql, frontend_recipe(source)]) is None


def test_unknown_components_cant_be_started(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="image-api"):
        recipe(_checkout(tmp_path), "image-api")


def test_repo_root_is_found_from_a_subdirectory(tmp_path: Path) -> None:
    source = _checkout(tmp_path)
    assert find_repo_root(source / "frontend" / "graphql-api") == source
    assert find_repo_root(tmp_path.parent) is None


def test_frontend_only_uses_a_local_graphql_api_when_there_is_one() -> None:
    assert frontend_env(4000)["LOCAL_GRAPHQL_API"] == "true"
    assert "LOCAL_GRAPHQL_API" not in frontend_env(None)


def test_server_wrapper_stops_the_whole_process_group_when_the_cli_goes_away(
    tmp_path: Path,
) -> None:
    pid_file = tmp_path / "grandchild.pid"
    script = f"sleep 60 & echo $! > {pid_file}; wait"
    server = Server.start(
        "test", ["sh", "-c", script], tmp_path, dict(os.environ), tmp_path / "test.log"
    )
    for _ in range(50):
        if pid_file.exists() and pid_file.read_text().strip():
            break
        time.sleep(0.1)
    grandchild = int(pid_file.read_text())

    server.signal_stop()
    server.process.wait(timeout=10)
    for _ in range(50):
        try:
            os.kill(grandchild, 0)
        except ProcessLookupError:
            return
        time.sleep(0.1)
    os.kill(grandchild, signal.SIGKILL)
    pytest.fail("the server's child outlived the CLI")
