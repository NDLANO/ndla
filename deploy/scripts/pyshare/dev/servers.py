import json
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import IO

FRONTEND = "ndla-frontend"
FRONTEND_PORT = 3001
FRONTEND_REDIRECT_PORT = 3002
EDITORIAL = "editorial-frontend"
EDITORIAL_PORT = 3000
FRONTENDS = "frontends"

# Runs "$@" in the wrapper's process group, which Server.start gives it, and stops the whole group (pnpm's
# children too) once the CLI goes away, even after kill -9: the CLI holds the write end of fd 3, so cat returns as
# soon as the CLI is gone. Not `set -m`: dash, Ubuntu's sh, only does job control with a terminal.
SERVER_WRAPPER = (
    'exec 3<&0; "$@" </dev/null 3<&- & child=$!; '
    "(cat <&3 >/dev/null; kill -TERM -$$ 2>/dev/null) & "
    'wait "$child"'
)

_output_lock = threading.Lock()


@dataclass(frozen=True)
class Recipe:
    """How to start a component from an ndla checkout."""

    name: str
    cwd: Path
    command: list[str]
    mill_module: str | None = None


def find_repo_root(start: Path) -> Path | None:
    for directory in [start, *start.parents]:
        if (directory / "backend").is_dir() and (directory / "frontend").is_dir():
            return directory
    return None


def recipe(source: Path, component: str) -> Recipe:
    backend = source / "backend"
    if (backend / component).is_dir():
        # The launcher, not `mill run`: mill's .env would override the test env.
        launcher = backend / "out" / component / "launcher.dest" / "run"
        return Recipe(component, backend, [str(launcher)], f"{component}.launcher")
    frontend = source / "frontend" / component
    if (frontend / "package.json").is_file():
        return Recipe(component, frontend, ["pnpm", "dev"])
    raise ValueError(f"Can't find {component} in {source}, so it can't be started")


def frontends_recipe(source: Path, apps: list[str]) -> Recipe:
    """One nx run for the frontend apps, which also builds and watches the packages they use (like the panda
    preset), so they start in a fresh checkout too."""
    command = ["pnpm", "exec", "nx", "run-many", "-t", "dev", "-p", ",".join(apps)]
    return Recipe(
        FRONTENDS,
        source / "frontend",
        [*command, "--outputStyle=stream"],
    )


def mill_modules(recipes: list[Recipe]) -> list[str]:
    return [r.mill_module for r in recipes if r.mill_module]


def build_command(recipes: list[Recipe]) -> list[str] | None:
    modules = mill_modules(recipes)
    if not modules:
        return None
    # mill takes everything after the first task as that task's arguments, so tasks are separated by +.
    tasks = [part for module in modules for part in ("+", module)][1:]
    return ["./mill", "--no-build-lock", *tasks]


def _local_graphql_env(graphql_port: int | None) -> dict[str, str]:
    if graphql_port is None:
        return {}
    return {"LOCAL_GRAPHQL_API": "true", "LOCAL_GRAPHQL_API_PORT": str(graphql_port)}


def frontends_env(
    environment: str, apps: list[str], graphql_port: int | None
) -> dict[str, str]:
    env = {"NDLA_ENVIRONMENT": environment, **_local_graphql_env(graphql_port)}
    if FRONTEND in apps:
        env["NDLA_FRONTEND_PORT"] = str(FRONTEND_PORT)
        env["NDLA_REDIRECT_PORT"] = str(FRONTEND_REDIRECT_PORT)
        env["FRONTEND_DOMAIN"] = f"http://localhost:{FRONTEND_PORT}"
    if EDITORIAL in apps:
        env["EDITORIAL_FRONTEND_PORT"] = str(EDITORIAL_PORT)
    return env


def main_checkouts(source: Path) -> list[Path]:
    """The repo's main checkout when source is a jj workspace or a git worktree, which don't get ignored files."""
    roots: list[Path] = []
    jj_repo = source / ".jj" / "repo"
    if jj_repo.is_file():
        roots.append(
            (jj_repo.parent / jj_repo.read_text().strip()).resolve().parent.parent
        )
    if (source / ".git").is_file():
        result = subprocess.run(
            [
                "git",
                "-C",
                str(source),
                "rev-parse",
                "--path-format=absolute",
                "--git-common-dir",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            roots.append(Path(result.stdout.strip()).parent)
    return [root for root in dict.fromkeys(roots) if root != source]


def frontend_config_dir(source: Path) -> Path | None:
    """frontend/ of the first checkout with the ignored frontend/.mise.toml: source, then its main checkout."""
    for root in [source, *main_checkouts(source)]:
        if (root / "frontend" / ".mise.toml").is_file():
            return root / "frontend"
    return None


def mise_env(directory: Path) -> dict[str, str]:
    result = subprocess.run(
        ["mise", "env", "--json", "-C", str(directory)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise ValueError(result.stderr.strip() or f"mise env failed in {directory}")
    env: dict[str, str] = json.loads(result.stdout)
    return env


def _relay(name: str, stream: IO[bytes], log: IO[bytes]) -> None:
    for line in iter(stream.readline, b""):
        log.write(line)
        log.flush()
        with _output_lock:
            sys.stdout.write(f"[{name}] {line.decode(errors='replace')}")
            sys.stdout.flush()
    log.close()


@dataclass
class Server:
    name: str
    process: subprocess.Popen[bytes]
    log_path: Path

    @staticmethod
    def start(
        name: str, command: list[str], cwd: Path, env: dict[str, str], log_path: Path
    ) -> "Server":
        log = open(log_path, "wb")  # noqa: SIM115 - closed in _relay()
        process = subprocess.Popen(
            ["sh", "-c", SERVER_WRAPPER, name, *command],
            cwd=cwd,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            process_group=0,
        )
        assert process.stdout
        threading.Thread(
            target=_relay, args=(name, process.stdout, log), daemon=True
        ).start()
        return Server(name, process, log_path)

    def alive(self) -> bool:
        return self.process.poll() is None

    def signal_stop(self) -> None:
        if self.process.stdin and not self.process.stdin.closed:
            self.process.stdin.close()

    def wait(self, deadline: float) -> None:
        try:
            self.process.wait(timeout=max(0.0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()


def stop_servers(servers: list[Server], timeout: float = 15) -> None:
    for server in servers:
        server.signal_stop()
    deadline = time.monotonic() + timeout
    for server in servers:
        server.wait(deadline)
