import argparse
import random
import subprocess
from argparse import Namespace
from datetime import UTC, datetime, timedelta
from typing import Any, cast

import dateutil
import tabulate

from pyshare.forward import forward_to_host

from .. import ndla_settings
from ..command import Command
from ..kubectl import Nodes
from ..ndla_utils import fail_with_message, get_selection
from ..onepassword.util.onepasswordfile import OnePasswordReferenceFile


def get_node_status(node: dict[Any, Any]) -> str:
    conditions = node.get("status", {}).get("conditions", [])
    for condition in conditions:
        if condition.get("type", "") == "Ready":
            return cast(str, condition.get("status", "Unknown"))
    return "Unknown"


def get_instance_type(node: dict[Any, Any]) -> str:
    labels = node.get("metadata", {}).get("labels", {})
    return cast(str, labels.get("node.kubernetes.io/instance-type", "n/a"))


def get_node_zone(node: dict[Any, Any]) -> str:
    labels = node.get("metadata", {}).get("labels", {})
    return cast(str, labels.get("topology.kubernetes.io/zone", "n/a"))


def get_capacity_type(node: dict[Any, Any]) -> str:
    labels = node.get("metadata", {}).get("labels", {})
    static_label = labels.get("eks.amazonaws.com/capacityType")
    karpenter_label = labels.get("karpenter.sh/capacity-type")
    result = static_label or karpenter_label or "n/a"
    return result.lower()


def get_node_age(node: dict[Any, Any]) -> timedelta | None:
    creation_timestamp = node.get("metadata", {}).get("creationTimestamp", "")
    if not creation_timestamp:
        return None
    created_time = dateutil.parser.isoparse(creation_timestamp)
    now = datetime.now(UTC)
    return now - created_time


def get_node_ip(node: dict[Any, Any]) -> str:
    return cast(
        str,
        node.get("metadata", {})
        .get("annotations", {})
        .get("alpha.kubernetes.io/provided-node-ip", "n/a"),
    )


def get_karpenter_managed(node: dict[Any, Any]) -> str:
    labels = node.get("metadata", {}).get("labels", {})
    if "karpenter.sh/nodepool" in labels:
        return "true"
    else:
        return "false"


def fix_ssh_key_permissions() -> None:
    """Fix permissions on the SSH private key file to be readable only by the user."""
    subprocess.run(
        ["chmod", "600", ndla_settings.worker_ssh_private_key_file],
        check=True,
    )


class NodeRepr:
    def __init__(self, node: dict[Any, Any]):
        self.node = node

        md = node.get("metadata", {})
        self.name = md.get("name", "n/a")
        self.status = get_node_status(node)
        self.instance_type = get_instance_type(node)
        self.zone = get_node_zone(node)
        self.capacity_type = get_capacity_type(node)
        self.ip = get_node_ip(node)
        self.age: timedelta | None = get_node_age(node)
        self.karpenter_managed = get_karpenter_managed(node)

    def get_age_str(self) -> str:
        if not self.age:
            return "n/a"
        days = self.age.days
        hours, remainder = divmod(self.age.seconds, 3600)
        minutes, _ = divmod(remainder, 60)

        age_parts = []
        if days > 0:
            age_parts.append(f"{days}d")
        if hours > 0:
            age_parts.append(f"{hours}h")
        if minutes > 0:
            age_parts.append(f"{minutes}m")

        return "".join(age_parts) if age_parts else "0m"

    def to_row(self) -> list[Any]:
        return [
            self.name,
            self.status,
            self.instance_type,
            self.zone,
            self.capacity_type,
            self.karpenter_managed,
            self.get_age_str(),
        ]


class SSHNodes(Command):
    @staticmethod
    def help() -> str:
        return "Opens a shell to a node in the specified environment"

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.env: str = self.args.environment

    def format_node_list(self, nodes: list[NodeRepr]) -> str:
        headers = [
            "#",
            "Name",
            "Ready",
            "Type",
            "Zone",
            "Capacity Type",
            "Karpenter Managed",
            "Age",
        ]
        rows = [[num] + x.to_row() for num, x in enumerate(nodes)]
        return tabulate.tabulate(rows, headers, tablefmt="plain")

    def spawn_forwarded_shell(self, node: NodeRepr) -> None:
        node_ip = node.ip
        if not node_ip:
            fail_with_message(
                f"Could not find node IP address for {node.name}, this is weird"
            )

        local_port = random.randint(20000, 40000)
        forward_string = f"{local_port}:{node_ip}:22"
        tunnel = forward_to_host(self.args.environment, forward_string)
        if not tunnel:
            fail_with_message(f"Could not establish tunnel to {forward_string}")

        file = OnePasswordReferenceFile("op://320-NDLA/ec2_worker_ssh_key/notesPlain")
        file.ensure_file_exists(ndla_settings.worker_ssh_private_key_file, 0o600)

        ssh_command = [
            "ssh",
            "-o",
            "StrictHostKeyChecking=no",
            "-p",
            str(local_port),
            "-i",
            ndla_settings.worker_ssh_private_key_file,
            "ec2-user@localhost",
        ]

        subprocess.run(ssh_command, check=False)
        if tunnel:
            tunnel.close()

    def start(self) -> None:
        if self.args.environment == ndla_settings.local_environment:
            print("Only for remote servers. Use docker ps to get local servers.")
            return

        cli = Nodes(self.args.environment)
        nodes = cli.list()
        node_reprs: list[NodeRepr] = [NodeRepr(node) for node in nodes]
        node_reprs.sort(key=lambda x: x.age or timedelta.max)

        print(self.format_node_list(node_reprs))
        selection = get_selection("Select node", 0, len(node_reprs) - 1)
        print("Selected", node_reprs[selection].name)
        print("Use ctrl-d (or `exit`) to terminate shell...")
        self.spawn_forwarded_shell(node_reprs[selection])

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = SSHNodes.help()
        parser.add_argument("environment", help="the target environment")
