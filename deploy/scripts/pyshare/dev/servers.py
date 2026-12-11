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


def frontend_recipe(source: Path) -> Recipe:
    return Recipe(FRONTEND, source / "frontend" / FRONTEND, ["pnpm", "dev"])


def build_command(recipes: list[Recipe]) -> list[str] | None:
    modules = [r.mill_module for r in recipes if r.mill_module]
    return ["./mill", "--no-build-lock", *modules] if modules else None


def frontend_env(graphql_port: int | None) -> dict[str, str]:
    env = {
        "NDLA_FRONTEND_PORT": str(FRONTEND_PORT),
        "NDLA_REDIRECT_PORT": str(FRONTEND_REDIRECT_PORT),
    }
    if graphql_port is not None:
        env["LOCAL_GRAPHQL_API"] = "true"
        env["LOCAL_GRAPHQL_API_PORT"] = str(graphql_port)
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
