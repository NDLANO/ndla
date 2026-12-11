from collections.abc import Callable
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit

DROPPED_KEYS = frozenset(
    {
        "JAVA_OPTS",
        "JAVA_TOOL_OPTIONS",
        "NODE_OPTIONS",
        "NDLA_IS_KUBERNETES",
        "APPLICATION_PORT",
        "PORT",
    }
)
DROPPED_PREFIXES = ("OTEL_",)


@dataclass(frozen=True)
class Forward:
    name: str
    remote_host: str
    remote_port: int
    local_port: int


class ForwardPlanner:
    """Hands out one local port per remote host:port, shared by every component in a session."""

    def __init__(self, allocate_port: Callable[[], int]):
        self._allocate_port = allocate_port
        self._forwards: dict[tuple[str, int], Forward] = {}

    def forward(self, name: str, host: str, port: int) -> int:
        existing = self._forwards.get((host, port))
        if existing:
            return existing.local_port
        forward = Forward(name, host, port, self._allocate_port())
        self._forwards[(host, port)] = forward
        return forward.local_port

    @property
    def forwards(self) -> list[Forward]:
        return list(self._forwards.values())


def component_for_host_key(key: str) -> str | None:
    if key.endswith("_API_HOST"):
        return key.removesuffix("_HOST").lower().replace("_", "-")
    return None


def split_host(value: str, default_port: int) -> tuple[str, int]:
    host, separator, port = value.rpartition(":")
    if separator and port.isdigit():
        return host, int(port)
    return value, default_port


def local_env(
    cluster_env: dict[str, str],
    local_port: int,
    local_components: dict[str, int],
    planner: ForwardPlanner,
) -> dict[str, str]:
    env = {
        key: value
        for key, value in cluster_env.items()
        if key not in DROPPED_KEYS and not key.startswith(DROPPED_PREFIXES)
    }

    if "META_SERVER" in env:
        port = int(env.get("META_PORT") or 5432)
        env["META_PORT"] = str(planner.forward("database", env["META_SERVER"], port))
        env["META_SERVER"] = "localhost"

    if env.get("SEARCH_SERVER"):
        url = urlsplit(env["SEARCH_SERVER"])
        if url.hostname:
            default_port = 443 if url.scheme == "https" else 80
            forwarded = planner.forward(
                "search", url.hostname, url.port or default_port
            )
            env["SEARCH_SERVER"] = urlunsplit(
                (
                    url.scheme,
                    f"localhost:{forwarded}",
                    url.path,
                    url.query,
                    url.fragment,
                )
            )

    if env.get("REDIS_HOST"):
        port = int(env.get("REDIS_PORT") or 6379)
        env["REDIS_PORT"] = str(planner.forward("valkey", env["REDIS_HOST"], port))
        env["REDIS_HOST"] = "localhost"

    for key, value in sorted(env.items()):
        if key != "API_GATEWAY_HOST" and not key.endswith("_API_HOST"):
            continue
        component = component_for_host_key(key)
        if component in local_components:
            env[key] = f"localhost:{local_components[component]}"
            continue
        host, port = split_host(value, 80)
        name = component or "internal-gateway"
        env[key] = f"localhost:{planner.forward(name, host, port)}"

    env["APPLICATION_PORT"] = str(local_port)
    env["PORT"] = str(local_port)
    return env


def _shell_quote(value: str) -> str:
    return "'" + value.replace("'", "'\\''") + "'"


def render_env_file(env: dict[str, str]) -> str:
    lines = [f"{key}={_shell_quote(value)}" for key, value in sorted(env.items())]
    return "\n".join(lines) + "\n"
