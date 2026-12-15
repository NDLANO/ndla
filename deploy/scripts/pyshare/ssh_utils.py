import json
import traceback
import random
import os
import socket
from subprocess import Popen

import tabulate
from time import sleep, time

from typing_extensions import Self

from .migrating.db_util import DBSecret
from .ndla_boto3 import AWSClient
import datetime
from .kubectl import Kubectl, Pods
from .ndla_utils import random_string
from . import ndla_settings as settings
from typing import TypedDict, Tuple, Any, cast

tabulate.PRESERVE_WHITESPACE = True
_serverlist_file = "/tmp/ndlaservers"


InstanceDict = TypedDict("InstanceDict", {"name": str, "instance": Any})


def get_running_ec2_instances(env: str) -> list[InstanceDict]:
    servers: list[InstanceDict] = []
    with AWSClient(env, "eu-west-1") as client:
        instances = client.ec2_resource.instances.filter(
            Filters=[{"Name": "instance-state-name", "Values": ["running"]}]
        )

        for instance in instances:
            instance_tags: list[Any] = getattr(instance, "tags") or []
            tags = {
                k: v for k, v in [(x["Key"].lower(), x["Value"]) for x in instance_tags]
            }
            if tags.get("environment", "unknown") != env:
                continue
            servers.append(
                {
                    "name": tags["name"],
                    "instance": instance,
                }
            )

        return servers


def format_server_list(servers: list[Any]) -> str:
    headers = ["#"] + list(servers[0].keys())
    rows = [[num] + list(server.values()) for num, server in enumerate(servers)]
    return tabulate.tabulate(rows, headers, tablefmt="plain")


ServerDict = TypedDict(
    "ServerDict",
    {
        "name": str,
        "public_ip": str,
        "private_ip": str,
        "instance_id": str,
        "ami": str,
        "uptime": str,
    },
)


def get_servers_uncached(env: str) -> list[ServerDict]:
    def _store_local(servers: list[ServerDict], env: str) -> None:
        obj = json.dumps({"updated": int(time()), "servers": servers}, indent=4)

        with open("%s.%s" % (_serverlist_file, env), "w") as f:
            f.write(obj)

    servers: list[ServerDict] = []
    for server in get_running_ec2_instances(env):

        def xstr(s: str | None) -> str:
            return s or ""

        instance = server["instance"]

        def timedelta_to_days_hours_minutes(
            td: datetime.timedelta,
        ) -> Tuple[int, int, int, int]:
            return td.days, td.seconds // 3600, (td.seconds // 60) % 60, td.seconds % 60

        time_delta = datetime.datetime.utcnow() - instance.launch_time
        up_days, up_hours, up_minutes, up_seconds = timedelta_to_days_hours_minutes(
            time_delta
        )

        entry: ServerDict = {
            "name": server["name"].split(".")[1],
            "public_ip": xstr(instance.public_ip_address),
            "private_ip": instance.private_ip_address,
            "instance_id": instance.instance_id,
            "ami": instance.image_id,
            "uptime": "{days: >3} days {hours: >2}h:{minutes: >2}m:{seconds: >2}s".format(
                days=up_days, hours=up_hours, minutes=up_minutes, seconds=up_seconds
            ),
        }
        servers.append(entry)

    servers = sorted(servers, key=lambda x: x["name"])
    _store_local(servers, env)
    return servers


def get_servers(env: str, force_update: bool) -> list[ServerDict]:
    def _get_local(env: str) -> Any | None:
        filename = "%s.%s" % (_serverlist_file, env)

        if not os.path.isfile(filename):
            return None

        f = open(filename, "r")
        return json.loads(f.read())

    local_file_update_interval = 60 * 30  # 30 minutes
    if force_update:
        return get_servers_uncached(env)

    obj = _get_local(env)
    if not obj:
        return get_servers_uncached(env)

    if int(time()) - obj["updated"] > local_file_update_interval:
        return get_servers_uncached(env)

    return cast(list[ServerDict], obj["servers"])


def build_ssh_into_component_server_command(
    jumpserver_ip: str, target_host_private_ip: str, extra_arguments: Any = None
) -> Any:
    return (
        ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null"]
        + (extra_arguments or [])
        + [
            "-o",
            "ProxyCommand ssh -W %h:%p -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null ndla@{}".format(
                jumpserver_ip
            ),
            "ndla@{}".format(target_host_private_ip),
        ]
    )


def find_jumpserver(
    servers: list[ServerDict], remove_from_list: bool = True
) -> ServerDict | None:
    index = [i for i, x in enumerate(servers) if "jumpserver" in x["name"]]
    if not index:
        return None
    if remove_from_list:
        return servers.pop(index[0])
    return servers[index[0]]


class PortForward:
    def __init__(
        self,
        env: str,
        remote_host: str,
        remote_port: int | str,
        local_port: int | None = None,
    ):
        self.remote_host = remote_host
        self.remote_port = remote_port
        self.local_bind_port = local_port or random.randint(20000, 40000)
        self.local_bind_address = "localhost"
        self.pod_port = 4444
        self.env = env

        self.retry_counter = 0
        self.retry_limit = 20

        self.p: Popen[Any] | None = None

        pod_name = "port-forward-{}".format(random_string(5).lower())
        command = "socat TCP-LISTEN:{proxy_port},fork TCP:{rmt_host}:{rmt_port}".format(
            proxy_port=self.pod_port,
            rmt_host=self.remote_host,
            rmt_port=self.remote_port,
        )
        self.pod_name = Kubectl(self.env).run(pod_name, "alpine/socat", command)

    def __enter__(self) -> Self:
        return self.start()

    def start(self) -> Self:
        self.p = Pods(self.env).port_forward(
            self.local_bind_port, self.pod_name, self.pod_port
        )
        while not self.__check_socket_open():
            sleep(0.3)
        return self

    def close(self) -> None:
        if self.p:
            self.p.kill()
        Pods(self.env).delete_pod(self.pod_name)

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if exc_type and exc_val and exc_tb:
            traceback.print_tb(exc_tb)
            print(exc_val)

        self.close()

    def __check_socket_open(self) -> bool:
        if self.retry_counter > self.retry_limit:
            if self.p:
                self.p.kill()
            Pods(self.env).delete_pod(self.pod_name)
            raise Exception(
                f"Too many retries to open connection to '{self.pod_name}'..."
            )

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex((self.local_bind_address, self.local_bind_port))
        sock.close()

        self.retry_counter += 1
        return result == 0


class FakeDbTunnel:
    local_bind_address = "localhost"
    local_bind_port = 5432


class FakeK3dTunnel(FakeDbTunnel):
    local_bind_address = "localhost"
    local_bind_port = 31020


class DbTunnel:
    """Opens a tunnel to database of component"""

    def __init__(self, environment: str, component: str, db_secrets: DBSecret):
        self.environment = environment
        self.component = component
        self.db_secrets = db_secrets
        self.tunnel: PortForward | None = None

    def __enter__(self) -> FakeDbTunnel | PortForward:
        if self.environment == settings.local_environment:
            return FakeDbTunnel()
        elif self.environment.startswith("k3d-"):
            return FakeK3dTunnel()
        else:
            self.tunnel = PortForward(
                self.environment, self.db_secrets.host, self.db_secrets.port
            )
            return self.tunnel.__enter__()

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if self.tunnel:
            self.tunnel.__exit__(exc_type, exc_val, exc_tb)
