import argparse
from datetime import UTC, datetime

import tabulate

from ..command import Command
from ..ndla_utils import fail_with_message, info_message
from .kube import DevKubectl
from .manifests import Manifest
from .session import (
    APP_LABEL,
    APP_NAME,
    COMPONENTS_ANNOTATION,
    USER_LABEL,
    dns_label,
    local_user,
)


def _sessions(kubectl: DevKubectl, user: str | None = None) -> list[Manifest]:
    selector = f"{APP_LABEL}={APP_NAME}"
    if user:
        selector += f",{USER_LABEL}={dns_label(user)}"
    return kubectl.list_by_label("jobs", selector)


def _duration(seconds: float) -> str:
    seconds = max(0, int(seconds))
    hours, rest = divmod(seconds, 3600)
    return f"{hours}h{rest // 60:02d}m"


def _row(job: Manifest, now: datetime) -> list[str]:
    metadata = job["metadata"]
    created = datetime.fromisoformat(metadata["creationTimestamp"])
    age = (now - created).total_seconds()
    deadline = job["spec"].get("activeDeadlineSeconds") or 0
    status = job.get("status", {})
    state = (
        "active"
        if status.get("active")
        else "ended"
        if status.get("succeeded") or status.get("failed")
        else "starting"
    )
    return [
        metadata["name"],
        metadata.get("labels", {}).get(USER_LABEL, ""),
        (metadata.get("annotations") or {}).get(COMPONENTS_ANNOTATION, ""),
        state,
        _duration(age),
        _duration(deadline - age),
    ]


class DevList(Command):
    @staticmethod
    def help() -> str:
        return "List dev tunnel sessions"

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = DevList.help()
        parser.add_argument("-e", "--environment", default="test", help="default: test")

    def start(self) -> None:
        jobs = _sessions(DevKubectl(self.args.environment))
        if not jobs:
            info_message("No dev tunnel sessions")
            return
        now = datetime.now(UTC)
        rows = [_row(job, now) for job in jobs]
        headers = ["session", "user", "components", "state", "age", "ends in"]
        print(tabulate.tabulate(rows, headers, tablefmt="plain"))


class DevStop(Command):
    @staticmethod
    def help() -> str:
        return "End dev tunnel sessions"

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = DevStop.help()
        parser.add_argument(
            "sessions", nargs="*", help="session names from `ndla dev list`"
        )
        parser.add_argument("-e", "--environment", default="test", help="default: test")
        parser.add_argument("--mine", action="store_true", help="end all your sessions")
        parser.add_argument(
            "--all", action="store_true", help="end everyone's sessions"
        )

    def start(self) -> None:
        kubectl = DevKubectl(self.args.environment)
        names: list[str] = list(self.args.sessions)
        if self.args.all:
            names += [job["metadata"]["name"] for job in _sessions(kubectl)]
        elif self.args.mine:
            names += [
                job["metadata"]["name"] for job in _sessions(kubectl, local_user())
            ]
        if not names:
            fail_with_message("Name the sessions to end, or use --mine or --all")
        for name in sorted(set(names)):
            info_message(f"Ending session {name}")
            kubectl.delete_job(name)
