import os
import signal
import subprocess
import time
from pathlib import Path

import pytest

from pyshare.dev.servers import (
    EDITORIAL,
    FRONTEND,
    Server,
    build_command,
    find_repo_root,
    frontend_config_dir,
    frontends_env,
    frontends_recipe,
    main_checkouts,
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
        "+",
        "draft-api.launcher",
    ]
    assert build_command(recipes[:1]) == [
        "./mill",
        "--no-build-lock",
        "article-api.launcher",
    ]
    assert build_command([graphql, frontends_recipe(source, [FRONTEND])]) is None


def test_frontends_run_in_one_nx_run_that_also_builds_their_packages(
    tmp_path: Path,
) -> None:
    frontends = frontends_recipe(tmp_path, [FRONTEND, EDITORIAL])
    assert frontends.cwd == tmp_path / "frontend"
    assert frontends.command[:4] == ["pnpm", "exec", "nx", "run-many"]
    assert "-t" in frontends.command and "dev" in frontends.command
    assert f"{FRONTEND},{EDITORIAL}" in frontends.command


def test_unknown_components_cant_be_started(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="image-api"):
        recipe(_checkout(tmp_path), "image-api")


def test_repo_root_is_found_from_a_subdirectory(tmp_path: Path) -> None:
    source = _checkout(tmp_path)
    assert find_repo_root(source / "frontend" / "graphql-api") == source
    assert find_repo_root(tmp_path.parent) is None


def test_frontends_only_use_a_local_graphql_api_when_there_is_one() -> None:
    assert frontends_env("test", [FRONTEND], 4000)["LOCAL_GRAPHQL_API"] == "true"
    assert "LOCAL_GRAPHQL_API" not in frontends_env("test", [FRONTEND], None)
    assert frontends_env("test", [EDITORIAL], None)["NDLA_ENVIRONMENT"] == "test"


def test_frontends_get_their_ports_and_link_to_the_local_ndla_frontend() -> None:
    both = frontends_env("test", [FRONTEND, EDITORIAL], None)
    assert both["NDLA_FRONTEND_PORT"] == "3001"
    assert both["EDITORIAL_FRONTEND_PORT"] == "3000"
    assert both["FRONTEND_DOMAIN"] == "http://localhost:3001"
    editorial = frontends_env("test", [EDITORIAL], None)
    assert "FRONTEND_DOMAIN" not in editorial
    assert "NDLA_FRONTEND_PORT" not in editorial


def test_frontend_config_is_found_in_the_main_checkout_of_a_jj_workspace(
    tmp_path: Path,
) -> None:
    main = _checkout(tmp_path / "main")
    (main / ".jj" / "repo").mkdir(parents=True)
    (main / "frontend" / ".mise.toml").write_text("")
    workspace = _checkout(tmp_path / "main" / ".claude" / "worktrees" / "ws")
    (workspace / ".jj").mkdir()
    (workspace / ".jj" / "repo").write_text("../../../../.jj/repo")

    assert main_checkouts(workspace) == [main.resolve()]
    assert frontend_config_dir(workspace) == main.resolve() / "frontend"
    assert main_checkouts(main) == []
    assert frontend_config_dir(main) == main / "frontend"


def test_frontend_config_is_found_in_the_main_checkout_of_a_git_worktree(
    tmp_path: Path,
) -> None:
    main = _checkout(tmp_path / "main")
    subprocess.run(["git", "init", "-q", str(main)], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(main),
            "-c",
            "commit.gpgsign=false",
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "init",
        ],
        check=True,
        env={
            **os.environ,
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@t",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@t",
        },
    )
    (main / "frontend" / ".mise.toml").write_text("")
    worktree = tmp_path / "worktree"
    subprocess.run(
        ["git", "-C", str(main), "worktree", "add", "-q", str(worktree)], check=True
    )

    assert frontend_config_dir(worktree) == main.resolve() / "frontend"


def test_no_frontend_config_anywhere(tmp_path: Path) -> None:
    assert frontend_config_dir(_checkout(tmp_path)) is None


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
