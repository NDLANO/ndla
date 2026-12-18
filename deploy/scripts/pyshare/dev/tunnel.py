import argparse
import io
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from types import FrameType
from typing import IO, NoReturn

from ..command import Command
from ..ndla_utils import (
    fail_with_message,
    info_message,
    milestone_message,
    warning_message,
)
from .kube import DevKubectl
from .local_env import Forward, ForwardPlanner, local_env, render_env_file
from .manifests import Manifest, job, service_patches
from .migrations import (
    applied_versions,
    local_migration_versions,
    pending_migrations,
)
from .servers import (
    EDITORIAL,
    EDITORIAL_PORT,
    FRONTEND,
    FRONTEND_PORT,
    FRONTENDS,
    Recipe,
    Server,
    build_command,
    find_repo_root,
    frontend_config_dir,
    frontends_env,
    frontends_recipe,
    mill_modules,
    mise_env,
    recipe,
    stop_servers,
)
from .session import (
    ALLOWED_ENVIRONMENTS,
    APP_LABEL,
    APP_NAME,
    COMPONENTS_ANNOTATION,
    JOB_ANNOTATION,
    SERVICE_ACCOUNT,
    USER_LABEL,
    Session,
    Target,
    create_session,
    local_user,
    parse_targets,
)

STATE_DIR = Path.home() / ".cache" / "ndla" / "dev-tunnel"
START_SCRIPT = Path(__file__).with_name("start.sh")
# How long your server may stop answering before test goes back to the component's own pods.
SERVER_GRACE_SECONDS = 10

# Runs "$@" so that it stops when the CLI goes away, even after kill -9: the CLI holds the write end of
# stdin, so cat returns as soon as the CLI's file descriptors are closed.
TIED_WRAPPER = (
    'exec 3<&0; "$@" </dev/null 3<&- & child=$!; '
    '(cat <&3 >/dev/null; kill -TERM "$child" 2>/dev/null) & '
    'wait "$child"'
)


class TunnelError(Exception):
    pass


@dataclass
class TiedProcess:
    name: str
    process: subprocess.Popen[bytes]
    log: IO[bytes] | None

    @staticmethod
    def start(
        name: str,
        command: list[str],
        log_path: Path | None,
        env: dict[str, str] | None = None,
        own_session: bool = True,
    ) -> "TiedProcess":
        log = open(log_path, "ab") if log_path else None  # noqa: SIM115 - closed in stop()
        process = subprocess.Popen(
            ["sh", "-c", TIED_WRAPPER, name, *command],
            stdin=subprocess.PIPE,
            stdout=log,
            stderr=subprocess.STDOUT if log else None,
            env=env,
            start_new_session=own_session,
        )
        return TiedProcess(name, process, log)

    def alive(self) -> bool:
        return self.process.poll() is None

    def stop(self, timeout: float = 5) -> None:
        if self.process.stdin and not self.process.stdin.closed:
            self.process.stdin.close()
        try:
            self.process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        if self.log:
            self.log.close()


@dataclass(frozen=True)
class ComponentConfig:
    env: dict[str, str]
    secret_keys: frozenset[str]


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port: int = sock.getsockname()[1]
        return port


def port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def wait_for_port(port: int, timeout: float) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return True
        except OSError:
            time.sleep(0.3)
    return False


def load_component(kubectl: DevKubectl, component: str) -> ComponentConfig:
    deployment = kubectl.get_optional("deployment", component)
    if deployment is None:
        fail_with_message(f"No deployment named {component} in {kubectl.context}")
    container = deployment["spec"]["template"]["spec"]["containers"][0]

    env: dict[str, str] = {}
    secret_keys: set[str] = set()
    for source in container.get("envFrom", []):
        prefix = source.get("prefix", "")
        if "configMapRef" in source:
            data = kubectl.configmap_data(source["configMapRef"]["name"])
        elif "secretRef" in source:
            data = kubectl.secret_data(source["secretRef"]["name"])
            secret_keys |= {prefix + key for key in data}
        else:
            continue
        env.update({prefix + key: value for key, value in data.items()})

    for item in container.get("env", []):
        name = item["name"]
        value_from = item.get("valueFrom", {})
        if "value" in item:
            env[name] = item["value"]
        elif "configMapKeyRef" in value_from:
            ref = value_from["configMapKeyRef"]
            env[name] = kubectl.configmap_data(ref["name"]).get(ref["key"], "")
        elif "secretKeyRef" in value_from:
            ref = value_from["secretKeyRef"]
            env[name] = kubectl.secret_data(ref["name"]).get(ref["key"], "")
            secret_keys.add(name)

    if kubectl.get_optional("service", component) is None:
        fail_with_message(f"No service named {component} in {kubectl.context}")
    return ComponentConfig(env, frozenset(secret_keys))


def _ignore_stop_signals() -> None:
    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, signal.SIG_IGN)


def _exit_on_signal(signum: int, _frame: FrameType | None) -> NoReturn:
    # `uv run` forwards a signal the whole process group also got, so it can arrive twice. A second one must not
    # cut the teardown short and leave test pointed at the laptop.
    _ignore_stop_signals()
    raise SystemExit(128 + signum)


class Tunnel:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.environment: str = args.environment
        if self.environment not in ALLOWED_ENVIRONMENTS:
            fail_with_message(
                f"ndla dev tunnel supports {', '.join(ALLOWED_ENVIRONMENTS)} only"
            )
        try:
            self.targets: list[Target] = parse_targets(args.targets, free_port)
        except ValueError as error:
            fail_with_message(str(error))
        if args.run and len(self.targets) != 1:
            fail_with_message(
                "--run starts one server. Leave it out to start every component's own "
                "server, or use --attach to start them yourself."
            )

        self.kubectl = DevKubectl(self.environment)
        self.port_forward: TiedProcess | None = None
        self.ssh: TiedProcess | None = None
        self.servers: dict[str, Server] = {}
        self.exited: set[str] = set()
        self.key_dir: str | None = None
        self.public_key = ""
        self.pod = ""
        self.session_created = False
        self.env_files: list[Path] = []
        self.redirected: set[str] = set()
        self.unanswered_since: dict[str, float] = {}
        self.redirect_failures: dict[str, int] = {}

    # Setup

    def run(self) -> int:
        self.session: Session = create_session(local_user(), self.targets)
        self.configs = {
            target.component: load_component(self.kubectl, target.component)
            for target in self.targets
        }
        planner = ForwardPlanner(free_port)
        local_components = {t.component: t.local_port for t in self.targets}
        self.envs = {
            target.component: local_env(
                self.configs[target.component].env,
                target.local_port,
                local_components,
                planner,
            )
            for target in self.targets
        }
        self.forwards: list[Forward] = planner.forwards
        STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.log_path = STATE_DIR / f"{self.session.name}.log"

        self.source = self.find_root()
        self.recipes = self.server_recipes()

        if self.args.dry_run:
            self.print_dry_run()
            return 0
        if self.kubectl.get_optional("serviceaccount", SERVICE_ACCOUNT) is None:
            fail_with_message(
                f"The dev tunnel isn't installed in {self.environment}: "
                f"set enable_dev_tunnel for it in tofu"
            )

        signal.signal(signal.SIGTERM, _exit_on_signal)
        signal.signal(signal.SIGHUP, _exit_on_signal)
        try:
            self.generate_key()
            self.claim_components()
            self.build()
            self.create_session()
            self.connect()
            self.check_migrations()
            self.write_env_files()
            self.start_servers()
            self.print_connected()
            return self.supervise()
        except TunnelError as error:
            warning_message(str(error))
            return 1
        except KeyboardInterrupt:
            return 130
        finally:
            self.teardown()

    def generate_key(self) -> None:
        self.key_dir = tempfile.mkdtemp(prefix="ndla-dev-tunnel-")
        key = Path(self.key_dir) / "key"
        subprocess.run(
            [
                "ssh-keygen",
                "-q",
                "-t",
                "ed25519",
                "-N",
                "",
                "-C",
                APP_NAME,
                "-f",
                str(key),
            ],
            check=True,
        )
        self.public_key = Path(f"{key}.pub").read_text().strip()

    def claim_components(self) -> None:
        for existing in self.kubectl.list_by_label("jobs", f"{APP_LABEL}={APP_NAME}"):
            metadata = existing["metadata"]
            annotations: dict[str, str] = metadata.get("annotations") or {}
            taken = set(annotations.get(COMPONENTS_ANNOTATION, "").split(","))
            overlap = sorted(taken & set(self.session.components))
            if not overlap:
                continue
            owner = metadata.get("labels", {}).get(USER_LABEL, "someone")
            if owner != self.session.user and not self.args.replace:
                raise TunnelError(
                    f"{', '.join(overlap)} is already tunnelled by {owner} "
                    f"(session {metadata['name']}). Use --replace to take over."
                )
            info_message(f"Replacing session {metadata['name']} by {owner}")
            for service in self.kubectl.redirected_services():
                if (
                    service["metadata"]["annotations"][JOB_ANNOTATION]
                    == metadata["name"]
                ):
                    self.kubectl.restore_service(service)
            self.kubectl.delete_job(metadata["name"], cascade="foreground", wait=True)

        # Left pointed at a tunnel by a session that ended without putting it back, which the janitor would
        # otherwise fix within a minute.
        for service in self.kubectl.redirected_services():
            if service["metadata"]["name"] in self.session.components:
                self.kubectl.restore_service(service)

    def create_session(self) -> None:
        manifest = job(
            self.session,
            self.public_key,
            START_SCRIPT.read_text(),
            int(self.args.max_hours * 3600),
        )
        self.kubectl.apply_objects([manifest])
        self.session_created = True
        self.pod = self.wait_for_pod()

    def wait_for_pod(self, timeout: float = 180) -> str:
        info_message("Waiting for the tunnel pod")
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for pod in self.kubectl.list_by_label(
                "pods", f"job-name={self.session.name}"
            ):
                status = pod.get("status", {})
                if status.get("phase") in ("Succeeded", "Failed"):
                    raise TunnelError("The tunnel pod stopped before it was ready")
                conditions: list[dict[str, str]] = status.get("conditions") or []
                if any(
                    c.get("type") == "Ready" and c.get("status") == "True"
                    for c in conditions
                ):
                    name: str = pod["metadata"]["name"]
                    return name
            time.sleep(2)
        raise TunnelError(f"The tunnel pod was not ready within {timeout:.0f}s")

    def ssh_command(self, port: int) -> list[str]:
        assert self.key_dir
        command = [
            "ssh",
            "-N",
            "-p",
            str(port),
            "-i",
            str(Path(self.key_dir) / "key"),
            "-o",
            "IdentitiesOnly=yes",
            "-o",
            "BatchMode=yes",
            "-o",
            "StrictHostKeyChecking=no",
            "-o",
            "UserKnownHostsFile=/dev/null",
            "-o",
            "LogLevel=ERROR",
            "-o",
            "ExitOnForwardFailure=yes",
            "-o",
            "ServerAliveInterval=10",
            "-o",
            "ServerAliveCountMax=3",
        ]
        for target in self.targets:
            command += [
                "-R",
                f"0.0.0.0:{target.reverse_port}:localhost:{target.local_port}",
            ]
        for forward in self.forwards:
            command += [
                "-L",
                f"127.0.0.1:{forward.local_port}:{forward.remote_host}:{forward.remote_port}",
            ]
        return command + ["root@127.0.0.1"]

    def connect(self, attempts: int = 3) -> None:
        for attempt in range(1, attempts + 1):
            self.stop_tunnel()
            local_port = free_port()
            self.port_forward = TiedProcess.start(
                "port-forward",
                self.kubectl.port_forward_command(self.pod, local_port, 22),
                self.log_path,
            )
            if not wait_for_port(local_port, 30):
                continue
            self.ssh = TiedProcess.start(
                "ssh", self.ssh_command(local_port), self.log_path
            )
            if self.forwards:
                ready = wait_for_port(self.forwards[0].local_port, 30)
            else:
                time.sleep(3)
                ready = True
            if ready and self.ssh.alive() and self.port_forward.alive():
                return
            info_message(f"Tunnel attempt {attempt} failed, see {self.log_path}")
        raise TunnelError(f"Could not open the tunnel, see {self.log_path}")

    def check_migrations(self) -> None:
        if self.args.allow_migrations:
            return
        for target in self.targets:
            cluster_env = self.configs[target.component].env
            env = self.envs[target.component]
            if "META_SERVER" not in cluster_env:
                continue
            source = self.find_source(target.component)
            if source is None:
                warning_message(
                    f"Could not find the ndla repo with backend/{target.component}, "
                    "so the migration check is skipped. Use --source to point at it."
                )
                continue
            applied = applied_versions(
                "localhost",
                int(env["META_PORT"]),
                env["META_RESOURCE"],
                env["META_USER_NAME"],
                env["META_PASSWORD"],
                env["META_SCHEMA"],
            )
            if applied is None:
                warning_message(
                    f"No migration history found for {target.component}, check skipped"
                )
                continue
            pending = pending_migrations(
                local_migration_versions(source, target.component), applied
            )
            if pending:
                raise TunnelError(
                    f"{target.component}: your checkout has migrations the {self.environment} "
                    f"database hasn't run ({', '.join(pending)}). Your server would run "
                    "them against the shared database on startup. Use --allow-migrations "
                    "if that's intended."
                )

    def find_root(self) -> Path | None:
        if self.args.source:
            return Path(self.args.source).expanduser().resolve()
        found = find_repo_root(Path.cwd())
        if found:
            return found
        from .. import ndla_settings

        return (
            Path(ndla_settings.monorepo_root) if ndla_settings.monorepo_root else None
        )

    def find_source(self, component: str) -> Path | None:
        if self.source and (self.source / "backend" / component).is_dir():
            return self.source
        return None

    def server_recipes(self) -> list[Recipe]:
        if self.args.attach and not self.args.frontend and not self.args.editorial:
            return []
        if self.source is None:
            fail_with_message(
                "Could not find your ndla checkout. Run this from it, point at it with --source, "
                "or use --attach to start the servers yourself."
            )
        recipes: list[Recipe] = []
        if not self.args.attach and not self.args.run:
            try:
                recipes = [recipe(self.source, t.component) for t in self.targets]
            except ValueError as error:
                fail_with_message(str(error))
        if self.frontend_apps:
            recipes.append(frontends_recipe(self.source, self.frontend_apps))
        return recipes

    @property
    def frontend_apps(self) -> list[str]:
        wanted = ((FRONTEND, self.args.frontend), (EDITORIAL, self.args.editorial))
        return [app for app, chosen in wanted if chosen]

    def frontend_apps_env(self) -> dict[str, str]:
        """The env from frontend/.mise.toml (logins and other secrets) for the frontends we start."""
        if self.source is None or not any(r.name == FRONTENDS for r in self.recipes):
            return {}
        directory = frontend_config_dir(self.source)
        if directory is None:
            warning_message(
                "No frontend/.mise.toml in your checkout or its main checkout, so the frontends "
                "start without its settings (logins won't work)"
            )
            return {}
        try:
            env = mise_env(directory)
        except ValueError as error:
            warning_message(
                f"Couldn't read the env from {directory}/.mise.toml: {error}"
            )
            return {}
        info_message(f"The frontends get the env from {directory}/.mise.toml")
        return env

    def build(self) -> None:
        command = build_command(self.recipes)
        if not command or self.source is None:
            return
        info_message(f"Building {', '.join(mill_modules(self.recipes))}")
        builder = Server.start(
            "build",
            command,
            self.source / "backend",
            dict(os.environ),
            STATE_DIR / f"{self.session.name}.build.log",
        )
        builder.process.wait()
        if builder.process.returncode != 0:
            raise TunnelError(
                f"The build failed, see {builder.log_path}. Nothing was changed in "
                f"{self.environment}."
            )

    def write_env_files(self) -> None:
        for target in self.targets:
            path = STATE_DIR / f"{self.session.name}.{target.component}.env"
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(descriptor, "w") as file:
                file.write(render_env_file(self.envs[target.component]))
            self.env_files.append(path)

    def start_servers(self) -> None:
        commands: list[tuple[str, list[str], Path, dict[str, str]]] = []
        if self.args.run:
            target = self.targets[0]
            commands.append(
                (target.component, ["sh", "-c", self.args.run], Path.cwd(), {})
            )
        graphql = next(
            (t.local_port for t in self.targets if t.component == "graphql-api"),
            None,
        )
        for item in self.recipes:
            if item.name == FRONTENDS:
                extra = frontends_env(self.environment, self.frontend_apps, graphql)
            else:
                extra = {}
            commands.append((item.name, item.command, item.cwd, extra))

        apps_env = self.frontend_apps_env()
        for name, command, cwd, extra in commands:
            config = apps_env if name == FRONTENDS else {}
            env = {**os.environ, **config, **self.envs.get(name, {}), **extra}
            # graphql-api would use API_URL over the test env's API_GATEWAY_HOST.
            env.pop("API_URL", None)
            self.servers[name] = Server.start(
                name, command, cwd, env, STATE_DIR / f"{self.session.name}.{name}.log"
            )

    def print_connected(self) -> None:
        milestone_message(f"Session {self.session.name} is connected")
        for target in self.targets:
            server = self.servers.get(target.component)
            started = f", log: {server.log_path}" if server else ""
            print(
                f"  {target.component}: localhost:{target.local_port}{started}. {self.environment} "
                "switches to it as soon as it answers there"
            )
        if not self.servers or self.args.attach:
            for path in self.env_files:
                print(f"  Test config for your server: set -a; . {path}; set +a")
        if FRONTENDS in self.servers:
            ports = {FRONTEND: FRONTEND_PORT, EDITORIAL: EDITORIAL_PORT}
            for app in self.frontend_apps:
                print(f"  {app}: http://localhost:{ports[app]}")
            print(f"  Frontends log: {self.servers[FRONTENDS].log_path}")
        print(
            "  Ctrl+C ends the session. If this process dies or your laptop sleeps, "
            f"{self.environment} goes back to the components' own pods within about a minute."
        )

    # Service redirects

    def current_service(self, component: str) -> Manifest:
        service = self.kubectl.get_optional("service", component)
        if service is None:
            raise TunnelError(f"The {component} service is gone")
        return service

    def redirect(self, target: Target) -> None:
        service = self.current_service(target.component)
        annotations: dict[str, str] = service["metadata"].get("annotations") or {}
        if annotations.get(JOB_ANNOTATION) != self.session.name:
            try:
                patch, _ = service_patches(service, self.session, target)
            except ValueError as error:
                raise TunnelError(str(error)) from error
            if not self.kubectl.patch_json("service", target.component, patch):
                raise TunnelError(
                    f"Could not point the {target.component} service at you"
                )
        self.redirected.add(target.component)
        milestone_message(
            f"{target.component} in {self.environment} → localhost:{target.local_port} "
            "(gateways and in-cluster calls)"
        )

    def restore(self, target: Target) -> None:
        service = self.kubectl.get_optional("service", target.component)
        annotations: dict[str, str] = (service or {}).get("metadata", {}).get(
            "annotations"
        ) or {}
        if (
            service
            and annotations.get(JOB_ANNOTATION) == self.session.name
            and not self.kubectl.restore_service(service)
        ):
            warning_message(
                f"Could not point {target.component} back at its own pods. "
                "The dev tunnel janitor does so within a minute of the session ending."
            )
        self.redirected.discard(target.component)

    def follow_local_servers(self) -> None:
        """Points each component at you while your server answers, and back at its own pods while it doesn't,
        so restarting your server doesn't break test for everyone else."""
        now = time.monotonic()
        for target in self.targets:
            component = target.component
            if port_open(target.local_port):
                self.unanswered_since.pop(component, None)
                if component not in self.redirected:
                    try:
                        self.redirect(target)
                        self.redirect_failures.pop(component, None)
                    except TunnelError as error:
                        failures = self.redirect_failures.get(component, 0) + 1
                        self.redirect_failures[component] = failures
                        if failures >= 3:
                            raise
                        warning_message(f"{error}, trying again")
                continue
            if component not in self.redirected:
                continue
            since = self.unanswered_since.setdefault(component, now)
            if now - since >= SERVER_GRACE_SECONDS:
                self.restore(target)
                info_message(
                    f"Your server on localhost:{target.local_port} isn't answering, so "
                    f"{component} uses its own pods until it does"
                )

    # Running

    def check_servers(self) -> int | None:
        """Reports servers that exited. Returns an exit code once every tunnelled one has."""
        for name, server in self.servers.items():
            if server.alive() or name in self.exited:
                continue
            self.exited.add(name)
            fallback = (
                f", so {name} in {self.environment} uses its own pods"
                if name in self.session.components
                else ""
            )
            warning_message(
                f"{name} exited ({server.process.returncode}){fallback}. See {server.log_path}"
            )
        tunnelled = [s for n, s in self.servers.items() if n in self.session.components]
        if tunnelled and all(not server.alive() for server in tunnelled):
            info_message("All your servers have exited, ending the session")
            return next(
                (s.process.returncode for s in tunnelled if s.process.returncode), 0
            )
        return None

    def supervise(self) -> int:
        failures = 0
        while True:
            code = self.check_servers()
            if code is not None:
                return code
            if (
                self.ssh
                and self.ssh.alive()
                and self.port_forward
                and self.port_forward.alive()
            ):
                failures = 0
                self.follow_local_servers()
                time.sleep(2)
                continue

            warning_message("Lost the tunnel, reconnecting")
            try:
                if self.kubectl.get_optional("job", self.session.name) is None:
                    info_message("The session ended in the cluster, starting it again")
                    self.redirected.clear()
                    self.create_session()
                else:
                    self.pod = self.wait_for_pod(timeout=30)
                self.connect()
                info_message("Reconnected")
                failures = 0
            except TunnelError as error:
                failures += 1
                warning_message(f"{error}, retrying")
                time.sleep(min(30, 2**failures))

    # Teardown

    def stop_tunnel(self) -> None:
        for process in (self.ssh, self.port_forward):
            if process:
                process.stop()
        self.ssh = None
        self.port_forward = None

    def teardown(self) -> None:
        _ignore_stop_signals()
        for step in (
            self.restore_all,
            self.stop_servers,
            self.stop_tunnel,
            self.end_session,
            self.remove_files,
        ):
            try:
                step()
            except (Exception, SystemExit) as error:  # noqa: BLE001
                warning_message(f"Cleanup step {step.__name__} failed: {error}")

    def restore_all(self) -> None:
        for target in self.targets:
            if target.component in self.redirected:
                self.restore(target)

    def stop_servers(self) -> None:
        if self.servers:
            stop_servers(list(self.servers.values()))

    def end_session(self) -> None:
        if self.session_created:
            info_message(f"Ending session {self.session.name}")
            self.kubectl.delete_job(self.session.name)

    def remove_files(self) -> None:
        for path in self.env_files:
            path.unlink(missing_ok=True)
        if self.key_dir:
            shutil.rmtree(self.key_dir, ignore_errors=True)

    def print_dry_run(self) -> None:
        manifest = job(
            self.session, "<public key>", "<start.sh>", int(self.args.max_hours * 3600)
        )
        print(json.dumps(manifest, indent=2))
        build = build_command(self.recipes)
        if build:
            print(f"\nBuild in {self.source}/backend: {' '.join(build)}")
        for item in self.recipes:
            print(f"Start {item.name} in {item.cwd}: {' '.join(item.command)}")
        if self.source and any(r.name == FRONTENDS for r in self.recipes):
            directory = frontend_config_dir(self.source)
            shown = f"{directory}/.mise.toml" if directory else "nowhere (not found)"
            print(f"The frontends get the env from {shown}")
        for target in self.targets:
            print(f"{target.component} listens on localhost:{target.local_port}")
        for target in self.targets:
            service = self.current_service(target.component)
            redirect, _ = service_patches(service, self.session, target)
            print(f"\nPatch for the {target.component} service:")
            print(json.dumps(redirect, indent=2))
        print("\nForwards from your laptop:")
        for forward in self.forwards:
            print(
                f"  localhost:{forward.local_port} → {forward.remote_host}:{forward.remote_port}"
                f" ({forward.name})"
            )
        for target in self.targets:
            secret_keys = self.configs[target.component].secret_keys
            print(f"\nEnvironment for {target.component}:")
            for key, value in sorted(self.envs[target.component].items()):
                shown = "<secret>" if key in secret_keys else value
                print(f"  {key}={shown}")


class DevTunnel(Command):
    @staticmethod
    def help() -> str:
        return "Send a component's test traffic to a server on your laptop"

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = DevTunnel.help()
        parser.add_argument(
            "targets",
            nargs="+",
            metavar="COMPONENT[:PORT]",
            help="component, and optionally the local port for its server, e.g. draft-api or "
            "draft-api:30022 (default: a free port, 4000 for graphql-api)",
        )
        parser.add_argument("-e", "--environment", default="test", help="default: test")
        servers = parser.add_mutually_exclusive_group()
        servers.add_argument(
            "--attach",
            action="store_true",
            help="don't start the servers: write their env files and wait for the servers you "
            "start yourself, e.g. in IntelliJ with a debugger",
        )
        servers.add_argument(
            "--run",
            metavar="COMMAND",
            help="start the server with this command instead (one component)",
        )
        parser.add_argument(
            "--frontend",
            action="store_true",
            help=f"also start {FRONTEND} on localhost:{FRONTEND_PORT}, using your graphql-api if "
            "it's one of the components",
        )
        parser.add_argument(
            "--editorial",
            action="store_true",
            help=f"also start {EDITORIAL} on localhost:{EDITORIAL_PORT}, linking to your "
            f"{FRONTEND} with --frontend",
        )
        parser.add_argument(
            "--replace",
            action="store_true",
            help="take over components someone else is tunnelling",
        )
        parser.add_argument(
            "--max-hours",
            type=float,
            default=12,
            help="the session ends after this many hours (default: 12)",
        )
        parser.add_argument(
            "--allow-migrations",
            action="store_true",
            help="start even if your checkout has migrations the environment hasn't run",
        )
        parser.add_argument(
            "--source",
            help="ndla checkout to start the servers from and check migrations against "
            "(default: found from the current directory, then $NDLA_HOME)",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="print the manifests, forwards and environment without creating anything",
        )

    def start(self) -> None:
        if isinstance(sys.stdout, io.TextIOWrapper):
            sys.stdout.reconfigure(line_buffering=True)
        sys.exit(Tunnel(self.args).run())
