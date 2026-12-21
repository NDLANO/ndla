import time
import traceback
from argparse import ArgumentParser

import kubernetes  # type: ignore[import-untyped]

from .command import Command
from .kubectl import Nodes
from .migrating.nodes import ReplaceK8sNodes
from .ndla_boto3 import AWSClient
from .ndla_utils import info_message


class RollNodes(Command):
    @staticmethod
    def _wait_until_nodes_ready(
        nodecli: Nodes, new_nodes: int, timeout: int = 120, interval: int = 10
    ) -> bool:
        end_time = time.time() + timeout

        info_message("Some nodes are not ready, waiting for them to start")

        while time.time() < end_time:
            non_ready_nodes = nodecli.get_non_ready_nodes()
            number_of_nodes = nodecli.list()
            if not non_ready_nodes and len(number_of_nodes) >= new_nodes:
                return True
            time.sleep(interval)
        nodes_string = ", ".join(non_ready_nodes)
        info_message(f"The following nodes are not ready: {nodes_string}")
        return False

    def start(self) -> None:
        if self.args.tag == "main_scaling_group-":
            self.args.tag = f"{self.args.tag}{self.args.environment}"
        self.env = self.args.environment
        self.keep_version = self.args.keep_version
        self.auto = self.args.auto
        kubernetes.config.load_kube_config(  # type: ignore[no-untyped-call]
            context=self.env
        )

        migrate_nodes = ReplaceK8sNodes(self.args)

        nodecli = Nodes(self.env)
        nodes = nodecli.list()
        self.node_names = {node["metadata"]["name"]: node for node in nodes}

        with AWSClient(self.env) as awsclient:
            response = awsclient.ec2.describe_instances()
            instances = migrate_nodes.parse_instances(response)

            asg_name = None
            desired_capacity = None
            asgs = awsclient.autoscaling.describe_auto_scaling_groups()
            for asg in asgs["AutoScalingGroups"]:
                for tag in asg["Tags"]:
                    if tag["Key"] == "Name" and tag["Value"] == self.args.tag:
                        asg_name = asg["AutoScalingGroupName"]
                        desired_capacity = asg["DesiredCapacity"]

            if asg_name is None or desired_capacity is None:
                raise RuntimeError(
                    f"Found no auto scaling group with tag Name={self.args.tag}"
                )

            filtered_instances = list(
                filter(
                    lambda instance: migrate_nodes.filter_instance(
                        instance, self.env, self.node_names
                    ),
                    instances,
                )
            )
            awsclient.autoscaling.update_auto_scaling_group(
                AutoScalingGroupName=asg_name, DesiredCapacity=desired_capacity * 2
            )

            try:
                if self._wait_until_nodes_ready(nodecli, desired_capacity * 2):
                    for instance in filtered_instances:
                        nodecli.cordon_node(instance.dns_name)
                    for instance in filtered_instances:
                        migrate_nodes.drain_and_terminate_instance(
                            instance, awsclient, nodecli, self.env, self.node_names
                        )
            except Exception as e:  # noqa: BLE001
                print(f"An error occurred: {e}")
                print(traceback.format_exc())

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="the target environment")
        parser.add_argument(
            "--tag",
            help="tag to target autoscaling group",
            default="main_scaling_group-",
        )
        parser.add_argument(
            "--keep-version",
            help="Specify version to skip killing nodes with specified number",
        )
        parser.add_argument(
            "--auto",
            action="store_true",
            help="Automatically delete next node if every pod/statefulset/daemonset seems to be fine.",
        )

    @staticmethod
    def help() -> str:
        return "Script performing rolling nodes within an environment."
