import argparse
import datetime
import json
import shutil
import subprocess
import sys
import textwrap
from collections import OrderedDict
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

import dacite
from termcolor import colored
from xtermcolor import colorize  # type: ignore[import-untyped]

from .. import ndla_settings
from ..command import Command
from ..exceptions import NdlaError
from ..ndla_boto3 import AWSClient
from ..ndla_utils import env_folders, get_all_local_components
from .log_level import AVAILABLE_ANSI_COLORS, LOG_LEVEL_COLORS, LOG_LEVEL_ORDER


@dataclass
class Logline:
    pod_name: str
    message: str


@dataclass
class Thrown:
    extendedStackTrace: str


@dataclass
class Source:
    class_: str | None
    line: int | None


key_mapping = {"class": "class_"}


def rename_key(key: str) -> str:
    return key_mapping.get(key, key)


def fix_keys(dictionary: Any) -> Any:
    empty = {}
    for k, v in dictionary.items():
        if isinstance(v, dict):
            empty[rename_key(k)] = fix_keys(v)
        else:
            empty[rename_key(k)] = v
    return empty


correlation_id_colors: OrderedDict[str, int] = OrderedDict()


def get_correlation_id_color(correlation_id: str) -> int:
    if correlation_id_colors.get(correlation_id):
        return correlation_id_colors[correlation_id]

    for color in AVAILABLE_ANSI_COLORS:
        if color not in correlation_id_colors.values():
            correlation_id_colors[correlation_id] = color
            return color

    first_color = correlation_id_colors.popitem(last=False)
    correlation_id_colors[correlation_id] = first_color[1]
    return first_color[1]


@dataclass
class GQLExtensions:
    stacktrace: list[str] | None
    status: int | None
    json: dict[Any, Any] | None


@dataclass
class GQLOperationInfo:
    operationName: str | None
    variables: dict[str, Any] | None


@dataclass
class GQLError:
    extensions: GQLExtensions | None
    message: str | None
    operationInfo: GQLOperationInfo | None


@dataclass
class ParsedMessage:
    message: str
    level: str | None
    stack: str | None
    timestamp: str | None
    service: str | None
    thrown: Thrown | None
    source: Source | None
    thread: str | None
    correlationID: str | None
    mdc: dict[str, str] | None
    exception: str | None
    logger: str | None
    graphqlError: GQLError | None
    extensions: GQLExtensions | None
    parsed_from_json: bool = True

    def get_stack_str(self) -> str:
        if self.stack:
            return f"\n{textwrap.indent(self.stack, prefix='  ')}"

        if self.thrown and self.thrown.extendedStackTrace:
            return f"\n{textwrap.indent(self.thrown.extendedStackTrace, prefix='  ')}"
        if self.exception:
            return f"\n{textwrap.indent(self.exception, prefix='  ')}"

        if self.extensions and self.extensions.stacktrace:
            return "\n{}".format(
                textwrap.indent("\n".join(self.extensions.stacktrace), prefix="  ")
            )
        if (
            self.graphqlError
            and self.graphqlError.extensions
            and self.graphqlError.extensions.stacktrace
        ):
            return "\n{}".format(
                textwrap.indent(
                    "\n".join(self.graphqlError.extensions.stacktrace), prefix="  "
                )
            )
        return ""

    def get_level_str(self) -> str:
        if self.parsed_from_json:
            return f"[{self.get_level()}]"

        return f"{colored('[', 'red')}{self.get_level()}{colored(']', 'red')}"

    def get_gql_error(self) -> str:
        if not self.graphqlError:
            return ""

        error_string = ""
        if self.graphqlError.operationInfo:
            error_string += f"\nOperation: {self.graphqlError.operationInfo.operationName} with variables:\n {json.dumps(self.graphqlError.operationInfo.variables, indent=2)}"
        error_string += f"\nGQL Error message: '{self.graphqlError.message}'"

        if self.graphqlError.extensions:
            error_string += "\nExtensions:"
            if self.graphqlError.extensions.status:
                error_string += f"\nStatusCode: {self.graphqlError.extensions.status}"
                error_string += (
                    f"\nJson: {json.dumps(self.graphqlError.extensions.json, indent=2)}"
                )

        return textwrap.indent(error_string, prefix="  ")

    def _get_level(self) -> str:
        if not self.level:
            return "INFO"
        return self.level.upper()

    def get_level(self) -> str:
        lvl = self._get_level()
        return colored(lvl, LOG_LEVEL_COLORS.get(lvl))

    def get_location(self, hide_location: bool) -> str:
        if hide_location:
            return ""
        if self.source:
            return f"{self.source.class_}#{self.source.line}: "

        if self.logger:
            return f"{self.logger}: "
        return ""

    def get_thread(self) -> str:
        if self.thread:
            return f"[{self.thread}] "
        return ""

    def mdc_get(self, key: str) -> str | None:
        if self.mdc:
            return self.mdc.get(key)
        return None

    def _get_correlation_id(self) -> str | None:
        if self.correlationID:
            return self.correlationID
        mdc_correlation_id = self.mdc_get("Correlation-ID")
        if mdc_correlation_id:
            return mdc_correlation_id
        return None

    def get_correlation_id(self, hide_correlation_id: bool) -> str:
        if hide_correlation_id:
            return ""

        correlation_id = self._get_correlation_id()
        if not correlation_id:
            return ""

        ansi_color = get_correlation_id_color(correlation_id)
        colored = colorize(correlation_id, ansi=ansi_color)  # type: ignore[no-untyped-call]
        return f"({colored}) "


def check_for_stern() -> None:
    x = shutil.which("stern")
    if not x:
        print("Dependency: `stern` not found, please install it to use this command...")
        print("https://github.com/stern/stern")
        sys.exit(1)


def check_for_awslogs() -> None:
    x = shutil.which("awslogs")
    if not x:
        print(
            "Dependency: `awslogs` not found, please install it to use this command..."
        )
        print("https://github.com/jorgebastida/awslogs")
        sys.exit(1)


available_colors = [
    "blue",
    "cyan",
    "green",
    "magenta",
    "red",
    "yellow",
    "light_blue",
    "light_cyan",
    "light_green",
    "light_magenta",
    "light_red",
    "light_yellow",
    "light_grey",
    "dark_grey",
    "white",
]


class Logs(Command):
    def __init__(self, args: argparse.Namespace):
        self.pod_name_colors: dict[str, str] = {}
        super().__init__(args)

    @staticmethod
    def help() -> str:
        level_str = "\n  ".join(
            [f"{level}: {i}" for i, level in enumerate(LOG_LEVEL_COLORS.keys())]
        )
        return f"""Print logs for a service in some environment
Log level rankings: \n  {level_str}"""

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = Logs.help()
        parser.epilog = f"""Examples:
  $ {parser.prog} test ndla-frontend         # tail logs for ndla-frontend in test environment
  $ {parser.prog} ndla-frontend --level warn # tail warnings and errors for ndla-frontend
  $ {parser.prog} test edlib --namespace edlib # tail logs for pods matching edlib in the edlib namespace
  $ {parser.prog} prod ndla-frontend --aws --start="1721009252" --end="1721009254" # get logs between unix timestamps
  $ {parser.prog} prod ndla-frontend --aws --start="2024-07-23T08:50:35" --end="2024-07-24T08:50:35" # get logs between unix timestamps
  """
        parser.formatter_class = argparse.RawTextHelpFormatter
        env = parser.add_argument(
            "environment",
            help="Environment to get logs from.",
        )
        env.completer = lambda **kwargs: env_folders(include_local=True)  # type: ignore[attr-defined]
        pqarg = parser.add_argument(
            "pod_query",
            nargs="?",
            help="Pod query to pass to stern, a regex matching pod name.",
        )
        pqarg.completer = lambda **kwargs: get_all_local_components()  # type: ignore[attr-defined]
        parser.add_argument(
            "--namespace",
            "-N",
            action="append",
            help="Kubernetes namespace to read logs from. Can be repeated. Defaults to all namespaces.",
        )
        parser.add_argument(
            "--hide-pod-names",
            "-p",
            action="store_true",
            help="Hide pod names from log lines",
        )
        parser.add_argument(
            "--hide-timestamp",
            "-t",
            action="store_true",
            help="Hide timestamp from log lines",
        )
        parser.add_argument(
            "--show-thread-name",
            "-s",
            action="store_true",
            help="Show the thread name in logs if available",
        )
        parser.add_argument(
            "--aws",
            action="store_true",
            help="Use awslogs cli to get cloudwatch logs instead of stern / kubernetes",
        )
        level_arg = parser.add_argument(
            "--level", "-l", help="Only show logs higher than or equal to this level."
        )

        level_arg.completer = lambda **kwargs: [  # type: ignore[attr-defined]
            x.lower() for x in list(LOG_LEVEL_COLORS.keys())
        ]
        parser.add_argument(
            "--since",
            help="Return logs newer than a relative duration like 5s, 2m, or 3h. (default 48h0m0s). Only works for remote environments.",
        )
        parser.add_argument(
            "--start",
            help="Start time. Works only with `--aws` flag. See format at https://github.com/jorgebastida/awslogs?tab=readme-ov-file#time-options or unix time.",
        )
        parser.add_argument(
            "--end",
            help="End time. Works only with `--aws` flag. See format at https://github.com/jorgebastida/awslogs?tab=readme-ov-file#time-options or unix time.",
        )

        parser.add_argument(
            "--hide-location", action="store_true", help="Hide source code location"
        )
        parser.add_argument(
            "--hide-correlation-id",
            "-c",
            action="store_true",
            help="Hide correlation id",
        )
        parser.add_argument(
            "--no-follow", "-n", action="store_true", help="Don't follow logs"
        )
        parser.add_argument(
            "--json",
            action="store_true",
            help="Output the raw json for the log line, usually not useful.",
        )
        parser.add_argument(
            "--filter",
            "-f",
            action="append",
            help="Only include logs that contain a string",
        )
        parser.add_argument(
            "--not-filter",
            "-v",
            action="append",
            help="Only include logs that doesn't contain a string",
        )

    def get_color(self, pod_name: str) -> str:
        if self.pod_name_colors.get(pod_name):
            return self.pod_name_colors[pod_name]

        for color in available_colors:
            if color not in self.pod_name_colors.values():
                self.pod_name_colors[pod_name] = color
                return color

        return "white"  # Ran out of colors, going white

    def parse_message(self, message: str) -> ParsedMessage:
        try:
            parsed = json.loads(message)
            fixed = fix_keys(parsed)
            converted = dacite.from_dict(ParsedMessage, fixed)
            return converted
        except Exception:  # noqa: BLE001
            return ParsedMessage(
                message=message,
                timestamp=None,
                service=None,
                stack=None,
                level=None,
                thrown=None,
                source=None,
                thread=None,
                correlationID=None,
                mdc=None,
                exception=None,
                logger=None,
                extensions=None,
                parsed_from_json=False,
                graphqlError=None,
            )

    def parse_stdin_line(self, line: bytes) -> Logline:
        return Logline(pod_name="stdin", message=line.decode("utf-8").strip())

    def parse_stern_line(self, line: bytes) -> Logline:
        try:
            loaded = json.loads(line.decode("utf-8"))
            pod_name = loaded["podName"]
            return Logline(
                pod_name=pod_name,
                message=loaded["message"],
            )
        except Exception:  # noqa: BLE001
            return self.parse_stdin_line(line)

    def parse_local_line(self, line: bytes) -> Logline:
        return Logline(
            pod_name=f"{self.args.pod_query}",
            message=line.decode("utf-8").strip(),
        )

    def parse_awslogs_line(self, line: bytes) -> Logline:
        loaded = json.loads(line.decode("utf-8"))
        pod_name = loaded.get("kubernetes", {}).get("pod_name", self.args.pod_query)
        # Fluent Bit drops `log` (Keep_Log Off) when it parsed the line as JSON into `data`
        message = (
            loaded["log"] if "log" in loaded else json.dumps(loaded.get("data", loaded))
        )
        return Logline(pod_name=pod_name, message=message)

    def should_render_level(self, level: str) -> bool:
        if not self.args.level:
            return True

        level_rank = LOG_LEVEL_ORDER.index(level.upper())
        level_rank_limit = LOG_LEVEL_ORDER.index(self.args.level.upper())
        return level_rank >= level_rank_limit

    def get_json_string(self, message: str) -> str:
        if self.args.json:
            try:
                loaded = json.loads(message)
                dumped = json.dumps(loaded, indent=2)
                return colored(f"\n{dumped}", "light_green")
            except json.decoder.JSONDecodeError:
                return ""
        return ""

    def should_filter(self, log_line: Logline) -> bool:
        if self.args.filter:
            for f in self.args.filter:
                if f not in log_line.message:
                    return True

        if self.args.not_filter:
            for f in self.args.not_filter:
                if f in log_line.message:
                    return True

        return False

    def add_filter_highlights(self, message: str) -> str:
        if self.args.filter:
            new_message = message
            for f in self.args.filter:
                new_message = new_message.replace(f, colored(f, "light_green"))
            return new_message
        return message

    def render_log_line(self, log_line: Logline) -> str | None:
        if self.should_filter(log_line):
            return None
        color = self.get_color(log_line.pod_name)
        colorized_pod_name = (
            f"{colored(log_line.pod_name, color)} "
            if not self.args.hide_pod_names
            else ""
        )
        parsed = self.parse_message(log_line.message)
        if not self.should_render_level(parsed.level or "INFO"):
            return None

        timestamp_str = (
            f"{parsed.timestamp} "
            if parsed.timestamp and not self.args.hide_timestamp
            else ""
        )
        stack = self.add_filter_highlights(parsed.get_stack_str())
        level = parsed.get_level_str()
        location = parsed.get_location(self.args.hide_location)
        thread = parsed.get_thread() if self.args.show_thread_name else ""
        correlation_id = parsed.get_correlation_id(self.args.hide_correlation_id)
        json_string = self.get_json_string(log_line.message)
        message = self.add_filter_highlights(parsed.message)
        gql_error = parsed.get_gql_error()

        return f"\n{colorized_pod_name}{level} {timestamp_str}{correlation_id}{thread}{location}{message}{stack}{gql_error}{json_string}"

    def parse_line(self, line: bytes) -> str | None:
        if self.args.environment == ndla_settings.local_environment:
            log_line = self.parse_local_line(line)
        elif self.args.aws:
            log_line = self.parse_awslogs_line(line)
        else:
            log_line = self.parse_stern_line(line)
        return self.render_log_line(log_line)

    def parse_timestamp(self, timestamp: str) -> str:
        if timestamp.isnumeric():
            ts_to_parse = int(timestamp)
            if ts_to_parse > 250000000000:
                d = datetime.datetime.fromtimestamp(ts_to_parse / 1000, datetime.UTC)
                datestr = d.replace(tzinfo=None).isoformat() + "Z"
                print(
                    f"Assuming timestamp '{timestamp}' is in milliseconds and resolves to: {datestr}"
                )
                return datestr
            else:
                d = datetime.datetime.fromtimestamp(ts_to_parse, datetime.UTC)
                datestr = d.replace(tzinfo=None).isoformat() + "Z"
                print(
                    f"Assuming timestamp '{timestamp}' is in seconds and resolves to: {datestr}"
                )
                return datestr

        return timestamp

    def read_aws_logs(self, env: str) -> subprocess.Popen[bytes]:
        check_for_awslogs()
        with AWSClient(env) as _:
            log_group = f"{env}-{self.args.pod_query}"
            cmd = ["awslogs", "get", log_group, "--no-group", "--no-stream"]
            if self.args.since and not self.args.start:
                cmd.extend(["--start", self.args.since])

            if self.args.start:
                cmd.extend(["--start", self.parse_timestamp(self.args.start)])

            if self.args.end:
                cmd.extend(["--end", self.parse_timestamp(self.args.end)])

            if not self.args.no_follow:
                cmd.append("--watch")

            return subprocess.Popen(
                cmd,
                bufsize=0,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )

    def read_docker_logs(self) -> subprocess.Popen[bytes]:
        cmd = ["docker", "logs", self.args.pod_query]
        if not self.args.no_follow:
            cmd.append("-f")

        return subprocess.Popen(
            cmd,
            bufsize=0,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def read_kubernetes_logs(self, env: str) -> subprocess.Popen[bytes]:
        check_for_stern()
        namespace_args = (
            [arg for ns in self.args.namespace for arg in ("-n", ns)]
            if self.args.namespace
            else ["-A"]
        )
        cmd = [
            "stern",
            "--context",
            env,
            *namespace_args,
            "--color",
            "always",
            "-o",
            "json",
            self.args.pod_query,
        ]
        if self.args.since:
            cmd += ["--since", self.args.since]

        if self.args.no_follow:
            cmd.append("--no-follow")

        return subprocess.Popen(
            cmd,
            bufsize=0,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def run_log_command(self, env: str) -> subprocess.Popen[bytes]:
        if self.args.aws:
            return self.read_aws_logs(env)
        elif env == ndla_settings.local_environment:
            return self.read_docker_logs()
        else:
            return self.read_kubernetes_logs(env)

    def read_stdin(self) -> Iterator[bytes]:
        for line in sys.stdin:
            yield line.encode("utf-8")

    def read_logs(self, env: str) -> Iterator[bytes]:
        if not self.args.pod_query:
            if sys.stdin.isatty():
                print(
                    "No pod_query or stdin detected. Please provide a pod_query or pipe logs to this command."
                )
                print("Example: ")
                print("  $ kubectl logs article-api-abc | ndla logs")
                print("  $ ndla logs prod article-api")
                sys.exit(1)
            else:
                return self.read_stdin()

        return self.read_process(self.run_log_command(env))

    def read_process(self, p: subprocess.Popen[bytes]) -> Iterator[bytes]:
        if not p.stdout:
            raise NdlaError("Failed to start logging subprocess")

        got_output = False
        for line in iter(p.stdout.readline, b""):
            got_output = True
            yield line

        if not got_output and self.args.aws and p.stderr:
            sys.stderr.buffer.write(p.stderr.read())
            sys.stderr.buffer.flush()

    def start(self) -> None:
        log_iterator = self.read_logs(self.args.environment)
        try:
            for line in log_iterator:
                parsed_line = self.parse_line(line)
                if parsed_line is None:
                    continue
                sys.stdout.buffer.write(bytes(parsed_line, "utf-8"))
                sys.stdout.buffer.flush()
        except KeyboardInterrupt:
            pass
