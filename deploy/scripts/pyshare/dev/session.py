import getpass
import hashlib
import re
from collections.abc import Callable
from dataclasses import dataclass

APP_LABEL = "app.kubernetes.io/name"
APP_NAME = "ndla-dev-tunnel"
SESSION_LABEL = "ndla.no/dev-session"
USER_LABEL = "ndla.no/dev-user"
COMPONENTS_ANNOTATION = "ndla.no/dev-components"
# Set on a component's Service while a session points it at the tunnel pod: the session's Job, and the JSON
# patch that puts the Service back.
JOB_ANNOTATION = "ndla.no/dev-tunnel-job"
RESTORE_ANNOTATION = "ndla.no/dev-tunnel-restore"
# Installed by tofu (dev_tunnel.tf). Lets tunnel pods put their Services back.
SERVICE_ACCOUNT = "ndla-dev-tunnel"

ALLOWED_ENVIRONMENTS = ("test",)
FIRST_REVERSE_PORT = 8080
# ndla-frontend's LOCAL_GRAPHQL_API expects graphql-api here.
DEFAULT_PORTS = {"graphql-api": 4000}
MAX_NAME_LENGTH = 63


@dataclass(frozen=True)
class Target:
    component: str
    local_port: int
    reverse_port: int


@dataclass(frozen=True)
class Session:
    name: str
    user: str
    targets: tuple[Target, ...]

    @property
    def components(self) -> list[str]:
        return [target.component for target in self.targets]

    def labels(self) -> dict[str, str]:
        return {APP_LABEL: APP_NAME, SESSION_LABEL: self.name, USER_LABEL: self.user}

    def selector(self) -> dict[str, str]:
        return {APP_LABEL: APP_NAME, SESSION_LABEL: self.name}


def parse_targets(values: list[str], pick_port: Callable[[], int]) -> list[Target]:
    targets: list[Target] = []
    for index, value in enumerate(values):
        component, separator, port = value.partition(":")
        if not component or (separator and not port.isdigit()):
            raise ValueError(f"Expected <component>[:<local port>], got '{value}'")
        if separator:
            local_port = int(port)
            if not 0 < local_port < 65536:
                raise ValueError(f"'{port}' is not a valid port in '{value}'")
        else:
            local_port = DEFAULT_PORTS.get(component) or pick_port()
        targets.append(Target(component, local_port, FIRST_REVERSE_PORT + index))

    components = [target.component for target in targets]
    duplicates = sorted({c for c in components if components.count(c) > 1})
    if duplicates:
        raise ValueError(f"Components given more than once: {', '.join(duplicates)}")
    return targets


def dns_label(value: str) -> str:
    return shorten(re.sub(r"[^a-z0-9-]+", "-", value.lower()).strip("-"))


def shorten(name: str) -> str:
    if len(name) <= MAX_NAME_LENGTH:
        return name
    digest = hashlib.sha1(name.encode()).hexdigest()[:8]
    return f"{name[: MAX_NAME_LENGTH - 9].rstrip('-')}-{digest}"


def resource_name(*parts: str) -> str:
    return dns_label("-".join(parts))


def local_user() -> str:
    return dns_label(getpass.getuser())


def create_session(user: str, targets: list[Target]) -> Session:
    return Session(
        name=resource_name("dev", *[target.component for target in targets]),
        user=dns_label(user),
        targets=tuple(targets),
    )
