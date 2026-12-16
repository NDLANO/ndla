#!/usr/bin/env python3
import argparse
import subprocess
import sys
import time
from typing import Any
from urllib.parse import urlparse

from .command import Command
from .kubectl import ConfigMaps, Pods, Secrets
from .ndla_utils import error_message, milestone_message, warning_message
from .OpenTofu import TofuOutput
from .ssh_utils import PortForward


def parse_connect_string(
    pod_string: str, default_ports: tuple[int, int] = (8080, 80)
) -> tuple[int, str, int] | None:
    parts = pod_string.split(":")
    ports = []
    name = None
    for part in parts:
        try:
            ports.append(int(part))
        except ValueError:
            name = part
    if not name or len(ports) > 2:
        error_message(f"Could not parse '{pod_string}', skipping...")
        return None

    if len(ports) == 0:
        warning_message(
            f"Ports not specified for {name}, defaulting to {default_ports[0]}:{name}:{default_ports[1]}"
        )
        ports = list(default_ports)

    remote_port = ports[-1]
    local_port = ports[0]

    return local_port, name, remote_port


def forward_to_pod(env: str, pod_string: str) -> Pods.PortForward | None:
    parsed = parse_connect_string(pod_string)
    if not parsed:
        return None

    local_port, component_name, remote_port = parsed

    tunnel = Pods.PortForward(env, component_name, remote_port, local_port)
    tunnel.start()
    return tunnel


def forward_to_host(env: str, pod_string: str) -> PortForward | None:
    parsed = parse_connect_string(pod_string)
    if not parsed:
        return None

    local_port, hostname, remote_port = parsed

    tunnel = PortForward(env, hostname, remote_port, local_port)
    tunnel.start()
    return tunnel


def forward_to_db(
    env: str,
    string: str,
    dbeaver: bool,
    master_credentials: dict[Any, Any] | None,
    tunnel_idx: int,
) -> PortForward | None:
    default_local_port = (
        5555 + tunnel_idx
    )  # Dumb but functional way to have multiple default ports
    parsed = parse_connect_string(string, default_ports=(default_local_port, 5432))

    if not parsed:
        return None

    local_port, name, _ = parsed
    cli = Secrets(env)
    component_master_creds = (master_credentials or {}).get(name)
    if component_master_creds:
        data = {
            "META_PASSWORD": component_master_creds.get("password"),
            "META_PORT": component_master_creds.get("port"),
            "META_RESOURCE": component_master_creds.get("database"),
            "META_SCHEMA": component_master_creds.get("schema"),
            "META_SERVER": ":".join(component_master_creds.get("host").split(":")[:-1]),
            "META_USER_NAME": component_master_creds.get("user"),
        }
    else:
        database_secrets = cli.get(f"{name}-database")
        if not database_secrets:
            warning_message(f"Could not get db secrets for {name}, skipping...")
            return None

        data = database_secrets.get("data", {})
    host = data.get("META_SERVER")
    remote_port = data.get("META_PORT", "5432")
    print(f"Printing {name} database credentials for simplicity:")
    for name, value in data.items():
        print(f"\t{name}={value}")

    forwarded = forward_to_host(env, f"{local_port}:{host}:{remote_port}")

    if dbeaver:
        open_dbeaver(data, local_port)

    return forwarded


def forward_to_elasticsearch(env: str, string: str) -> PortForward | None:
    parsed = parse_connect_string(string, default_ports=(9999, 9200))

    if not parsed:
        return None

    local_port, name, _ = parsed

    cli = ConfigMaps(env)
    config = cli.get(f"{name}-search") or {}
    server = config.get("data", {}).get("SEARCH_SERVER")

    if not server:
        return None

    parsed_server = urlparse(server)
    forwarded = forward_to_host(
        env, f"{local_port}:{parsed_server.hostname}:{parsed_server.port}"
    )

    return forwarded


def forward_to_valkey(env: str, string: str) -> PortForward | None:
    parsed = parse_connect_string(string, default_ports=(6379, 6379))

    if not parsed:
        return None

    local_port, name, _ = parsed

    cli = ConfigMaps(env)
    config = cli.get(f"{name}-valkey-config") or {}
    server = config.get("data", {}).get("REDIS_HOST")
    port = config.get("data", {}).get("REDIS_PORT", 6379)

    if not server:
        return None

    parsed_server = urlparse(f"http://{server}")
    forwarded = forward_to_host(env, f"{local_port}:{parsed_server.hostname}:{port}")

    return forwarded


def open_dbeaver(data: dict[str, Any], local_port: int | str) -> None:
    driver = data.get("META_DRIVER", "postgresql")
    name = data.get("META_SCHEMA", "")

    match sys.platform:
        case "darwin":
            binary = "/Applications/DBeaver.app/Contents/MacOS/dbeaver"
        case _:
            binary = "dbeaver"

    if name:
        name += "-"
    command = [
        binary,
        "-con",
        f"name=NDLA-{name}{data.get('META_RESOURCE')}-{data.get('META_USER_NAME')}|driver={driver}|host=localhost|port={local_port}|database={data.get('META_RESOURCE')}|openConsole=true|user={data.get('META_USER_NAME')}|password={data.get('META_PASSWORD')}",
    ]
    subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def get_db_credentials_from_tofu(environment: str) -> dict[str, Any]:
    master_secrets = TofuOutput(environment).databases()
    return master_secrets


class Forward(Command):
    def start(self) -> None:
        tunnels: list[PortForward | Pods.PortForward] = []
        t: PortForward | Pods.PortForward | None
        for c in self.args.component or []:
            t = forward_to_pod(self.args.environment, c)
            if t:
                milestone_message(
                    f"Tunnel {t.local_bind_port}:{t.pod_name}:{t.pod_port} in {self.args.environment} established"
                )
                tunnels.append(t)

        for h in self.args.remote_host or []:
            t = forward_to_host(self.args.environment, h)
            if t:
                milestone_message(
                    f"Tunnel {t.local_bind_port}:{t.remote_host}:{t.remote_port} in {self.args.environment} established"
                )
                tunnels.append(t)

        for e in self.args.elasticsearch or []:
            t = forward_to_elasticsearch(self.args.environment, e)
            if t:
                milestone_message(
                    f"Tunnel {t.local_bind_port}:{t.pod_name}:{t.pod_port} in {self.args.environment} established"
                )
                tunnels.append(t)

        for v in self.args.valkey or []:
            t = forward_to_valkey(self.args.environment, v)
            if t:
                milestone_message(
                    f"Tunnel {t.local_bind_port}:{t.pod_name}:{t.pod_port} in {self.args.environment} established"
                )
                tunnels.append(t)

        if self.args.data_master:
            data_master_credentials = get_db_credentials_from_tofu(
                self.args.environment
            )
        else:
            data_master_credentials = None

        for d in self.args.database or []:
            t = forward_to_db(
                self.args.environment,
                d,
                self.args.dbeaver,
                data_master_credentials,
                len(tunnels),
            )
            if t:
                milestone_message(
                    f"Tunnel {t.local_bind_port}:{t.remote_host}:{t.remote_port} in {self.args.environment} established"
                )
                tunnels.append(t)

        try:
            while True:
                time.sleep(5)
        except KeyboardInterrupt:
            print("Closing tunnels...")

        for t in tunnels:
            t.close()
            milestone_message(
                f"Tunnel {t.local_bind_port}:{t.remote_host}:{t.remote_port} in {self.args.environment} closed..."
            )

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Perform port forwarding related tasks"
        parser.epilog = f"""Examples:
    $ {parser.prog} test -d 5555:article-api            # Open tunnel from local port 5555 to article-api's database
    $ {parser.prog} test -c 5555:image-api:80           # Open tunnel from local port 5555 image-api pod port 80
    $ {parser.prog} test -r 5555:some-url:80            # Open tunnel from local port 5555 some-url's port 80 from inside the cluster
    $ {parser.prog} test -e 5555:article-api            # Open tunnel from local port 5555 article-api's elasticsearch cluster
    $ {parser.prog} test -v 5555:backend                # Open tunnel from local port 5555 backend's valkey cluster
    $ {parser.prog} test -b -d draft-api -d article-api # Open tunnels on default ports for draft-api & article-api and launch dbeaver with connections
            """
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument("environment", help="The target environment")
        parser.add_argument(
            "--component",
            "-c",
            action="append",
            help="Forward port directly to a pod of a component in the format of "
            "<localport>:<component-name>:<remoteport> "
            "Can be specified multiple times.",
        )
        parser.add_argument(
            "--elasticsearch",
            "-e",
            action="append",
            help="Forward port directly to an elasticsearch pod related to a component in the format of "
            "<localport>:<component-name> "
            "Can be specified multiple times.",
        )
        parser.add_argument(
            "--valkey",
            "-v",
            action="append",
            help="Forward port directly to a valkey cache in the format of "
            "<localport>:<component-name>:<remoteport> "
            "Can be specified multiple times.",
        )
        parser.add_argument(
            "--remote-host",
            "-r",
            action="append",
            help="Forward port to a remote host in the kubernetes environment."
            "Specified in format of: <localport>:<remotehost>:<remoteport> "
            "Can be specified multiple times.",
        )
        parser.add_argument(
            "--database",
            "-d",
            action="append",
            help="Forward port to the database of component in the format of "
            "<localport>:<component-name> "
            "Can be specified multiple times.",
        )
        parser.add_argument(
            "--dbeaver",
            "-b",
            action="store_true",
            help="Open database connections in dbeaver (Requires dbeaver to be on path as 'io.dbeaver.DBeaverCommunity')",
        )
        parser.add_argument(
            "--data-master",
            "-m",
            action="store_true",
            help="Use data_master credentials for database connections",
        )

    @staticmethod
    def help() -> str:
        return "Perform port forwarding related tasks"
