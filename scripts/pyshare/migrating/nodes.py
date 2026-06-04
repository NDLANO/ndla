#!/usr/bin/env python3
import argparse
import time
from typing import Any, cast

import kubernetes  # type: ignore[import-untyped]
from kubernetes.client.models import (  # type: ignore[import-untyped]
    V1DaemonSetList,
    V1PodList,
    V1StatefulSetList,
)

from ..ndla_boto3 import AWSClient
from ..command import Command
from ..ndla_utils import (
    confirm,
    info_message,
    milestone_message,
    warning_message,
    fail_with_message,
)
from ..kubectl import Nodes
from termcolor import colored


class EC2Instance:
    def __init__(
        self,
        instance_id: str,
        instance_type: str,
        dns_name: str,
        tags: dict[str, str],
        state: str,
    ):
        self.instance_id = instance_id
        self.instance_type = instance_type
        self.dns_name = dns_name
        self.tags = tags
        self.state = state

    def __repr__(self) -> str:
        return "\tInstanceID: {}\n\tInstanceType: {}\n\tEnvironment: {}\n\tState: {}\n\tDNSName/NodeID: {}\n\tAutoscalingGroup: {}".format(
            self.instance_id,
            self.instance_type,
            self.tags.get("Environment", "Unknown"),
            self.state,
            self.dns_name,
            self.tags.get("aws:autoscaling:groupName", "Unkown/Missing"),
        )


class ReplaceK8sNodes(Command):
    node_names: dict[Any, Any] = {}

    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.env = self.args.environment

    @staticmethod
    def help() -> str:
        return "This command loops through nodes in a k8s cluster and cordons, drains, then deletes them. Useful for upgrading workers."

    def parse_instances(self, res: dict[Any, Any]) -> list[EC2Instance]:
        instances = []
        for reservation in res["Reservations"]:
            for instance in reservation["Instances"]:
                tags = {x["Key"]: x["Value"] for x in instance.get("Tags", {})}
                io = EC2Instance(
                    instance["InstanceId"],
                    instance["InstanceType"],
                    instance["PrivateDnsName"],
                    tags,
                    instance["State"]["Name"],
                )
                instances.append(io)
        return instances

    @staticmethod
    def filter_instance(
        instance: EC2Instance, env: str, node_names: dict[Any, Any]
    ) -> bool:
        correct_env = env == instance.tags.get("Environment")
        is_running = instance.state == "running"
        exists_in_cluster = instance.dns_name in node_names

        return correct_env and is_running and exists_in_cluster

    def terminate_aws_instance(self, aws_cli: AWSClient, instance: EC2Instance) -> None:
        info_message(
            "Terminating EC2 Instance with id: '{}'".format(instance.instance_id)
        )
        aws_cli.ec2.terminate_instances(InstanceIds=[instance.instance_id])

    def attempt_delete(self, cli: Nodes, node_name: str) -> None:
        info_message("Attempting delete, Ctrl-C to cancel...")
        try:
            delete_success = cli.delete_node(node_name)
        except KeyboardInterrupt:
            delete_success = False
            warning_message("Canceled delete.")

        if not delete_success:
            warning_message(f"Deleting '{node_name}' failed...")
            if not confirm("Continue?", default=False):
                fail_with_message("Canceled by user...")

    def attempt_drain(self, cli: Nodes, node_name: str) -> None:
        info_message("Attempting drain, Ctrl-C to cancel...")
        try:
            drain_success = cli.drain_node(node_name)
        except KeyboardInterrupt:
            drain_success = False
            warning_message(
                "Canceled draining of node, please drain manually before continuing..."
            )
        if not drain_success:
            warning_message(f"Draining '{node_name}' failed...")
            if not confirm("Continue?", default=False):
                fail_with_message("Canceled by user...")

    def check_statefulset_state(self) -> bool:
        statefuls = cast(
            V1StatefulSetList,
            kubernetes.client.AppsV1Api().list_stateful_set_for_all_namespaces(),
        )
        for stateful in statefuls.items or []:
            avail = stateful.status.available_replicas
            ready = stateful.status.ready_replicas
            expected = stateful.status.replicas
            if avail != expected or ready != expected:
                return False
        return True

    def check_daemonset_state(self) -> bool:
        daemonsets = cast(
            V1DaemonSetList,
            kubernetes.client.AppsV1Api().list_daemon_set_for_all_namespaces(),
        )
        for daemon in daemonsets.items or []:
            s = daemon.status
            expected = s.desired_number_scheduled
            if expected == 0:
                return True
            if (
                s.current_number_scheduled != expected
                or s.number_available != expected
                or s.number_ready != expected
            ):
                return False
        return True

    def check_pod_state(self) -> bool:
        pods = cast(
            V1PodList, kubernetes.client.CoreV1Api().list_pod_for_all_namespaces()
        )
        for pod in pods.items or []:
            cs = pod.status.container_statuses
            if pod.status.phase not in ["Running", "Succeeded"]:
                return False
            if not cs:
                return False
        return True

    def ask_next_node(self, version: str) -> bool:
        """Ask if we should delete node.
        If `--auto` is specified, check for state of pods until all states are good.
        If `--keep-version` is specified, versions other than the specified ones are skipped.
        """
        if not self.check_version(version):
            return False

        if not self.args.auto:
            return confirm("Do you want to drain and delete this node?", default=True)

        required_goods_in_a_row = 3
        good_in_a_row = 0

        while True:
            print(".")

            if good_in_a_row == 0:
                time.sleep(1)
            else:
                time.sleep(3)

            if good_in_a_row >= required_goods_in_a_row:
                break
            if not self.check_statefulset_state():
                good_in_a_row = 0
                continue
            if not self.check_daemonset_state():
                good_in_a_row = 0
                continue
            if not self.check_pod_state():
                good_in_a_row = 0
                continue

            good_in_a_row += 1

        info_message("All checked states was good, moving on")
        return True

    def check_version(self, version: str) -> bool:
        if not self.args.keep_version:
            return True

        is_keep_version = self.args.keep_version in version
        return not is_keep_version

    def drain_and_terminate_instance(
        self,
        instance: EC2Instance,
        awscli: AWSClient,
        nodecli: Nodes,
        env: str,
        node_names: dict[str, Any],
    ) -> None:
        if (
            instance.state == "running"
            and instance.tags.get("Environment", "Unknown") == env
        ):
            node = node_names.get(instance.dns_name, {})
            labels = node.get("metadata", {}).get("labels", {})
            spot = (
                True if labels.get("node.kubernetes.io/lifecycle") == "spot" else False
            )
            spotcolor = "green" if spot else "red"
            roles = [
                key.split("/")[-1]
                for key, val in labels.items()
                if key.startswith("node.kubernetes.io") and val == "true"
            ]
            kube_version = (
                node.get("status", {})
                .get("nodeInfo", {})
                .get("kubeletVersion", "UNKNOWN")
            )

            info_message(
                f"Node was found both in AWS and K8s: \n\tNodeID: '{instance.dns_name}'\n\tRoles: [{','.join(roles)}]\n\tKubeVersion: {kube_version}\n\t"
                + colored(f"SpotInstance: {spot}", spotcolor)
                + f"\n{instance}"
            )
            if self.ask_next_node(kube_version):
                self.attempt_drain(nodecli, instance.dns_name)
                self.attempt_delete(nodecli, instance.dns_name)
                self.terminate_aws_instance(awscli, instance)
                milestone_message(
                    f"Node '{instance.dns_name}' was handled successfully..."
                )
                milestone_message(
                    "It might be a good idea to wait until pods are moved successfully to other nodes before terminating the next node."
                )
            else:
                milestone_message(f"Skipping: \n{instance}")

    def _check_if_node_matches_filter(self, node: dict[Any, Any]) -> bool:
        if len(self.args.node) == 0:
            return True

        for n in self.args.node:
            if n in node["metadata"]["name"]:
                return True

        return False

    def update_nodes_to_delete(self, nodecli: Nodes) -> None:
        nodes = nodecli.list()
        self.node_names = {
            node["metadata"]["name"]: node
            for node in nodes
            if self._check_if_node_matches_filter(node)
        }

    def start(self) -> None:
        kubernetes.config.load_kube_config(  # type: ignore[no-untyped-call]
            context=self.env
        )

        nodecli = Nodes(self.env, verbose=True)
        self.update_nodes_to_delete(nodecli)

        with AWSClient(self.env) as awscli:
            response = awscli.ec2.describe_instances()
            instances = self.parse_instances(response)

            filtered_instances = list(
                filter(
                    lambda instance: self.filter_instance(
                        instance, self.env, self.node_names
                    ),
                    instances,
                )
            )
            for instance in filtered_instances:
                self.drain_and_terminate_instance(
                    instance, awscli, nodecli, self.env, self.node_names
                )

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = ReplaceK8sNodes.help()
        parser.add_argument("environment", help="Environment to remove nodes in.")
        parser.add_argument(
            "node", nargs="*", help="Node(s) to remove. Can be a partial match."
        )
        parser.add_argument(
            "--auto",
            action="store_true",
            help="Automatically delete next node if every pod/statefulset/daemonset seems to be fine.",
        )
        parser.add_argument(
            "--keep-version",
            help="Specify version to skip killing nodes with specified number",
        )
