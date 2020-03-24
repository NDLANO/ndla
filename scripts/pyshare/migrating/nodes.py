#!/usr/bin/env python3
import subprocess
from ..ndla_boto3 import AWSClient
from .MigrateCommand import MigrateCommand
from .. import ndla_settings as settings
from ..ndla_utils import confirm, info_message, milestone_message, warning_message, fail_with_message
from ..kubectl import Nodes
from termcolor import colored


class EC2Instance:
    def __init__(self, instance_id, instance_type, dns_name, tags, state):
        self.instance_id = instance_id
        self.instance_type = instance_type
        self.dns_name = dns_name
        self.tags = tags
        self.state = state

    def __repr__(self):
        return "\tInstanceID: {}\n\tInstanceType: {}\n\tEnvironment: {}\n\tState: {}\n\tDNSName/NodeID: {}\n\tAutoscalingGroup: {}".format(
            self.instance_id,
            self.instance_type,
            self.tags.get('Environment', 'Unknown'),
            self.state,
            self.dns_name,
            self.tags.get('aws:autoscaling:groupName', 'Unkown/Missing')
        )


class ReplaceK8sNodes(MigrateCommand):
    node_names = []
    env = None

    @staticmethod
    def help():
        return "This command loops through nodes in a k8s cluster and cordons, drains, then deletes them. Useful for upgrading workers."

    def parse_instances(self, res):
        instances = []
        for reservation in res['Reservations']:
            for instance in reservation['Instances']:
                tags = {x['Key']: x['Value'] for x in instance.get('Tags', {})}
                io = EC2Instance(instance['InstanceId'], instance['InstanceType'], instance['PrivateDnsName'], tags,
                                 instance['State']['Name'])
                instances.append(io)
        return instances

    def filter_instance(self, instance):
        correct_env = self.env == instance.tags.get('Environment')
        is_running = instance.state == 'running'
        exists_in_cluster = instance.dns_name in self.node_names

        return correct_env and is_running and exists_in_cluster

    def terminate_aws_instance(self, aws_cli, instance):
        info_message("Terminating EC2 Instance with id: '{}'".format(instance.instance_id))
        aws_cli.ec2.terminate_instances(InstanceIds=[instance.instance_id])

    def attempt_delete(self, cli, node_name):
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

    def attempt_drain(self, cli, node_name):
        info_message("Attempting drain, Ctrl-C to cancel...")
        try:
            drain_success = cli.drain_node(node_name)
        except KeyboardInterrupt:
            drain_success = False
            warning_message("Canceled draining of node, please drain manually before continuing...")
        if not drain_success:
            warning_message(f"Draining '{node_name}' failed...")
            if not confirm("Continue?", default=False):
                fail_with_message("Canceled by user...")

    def start(self):
        self.env = self.args.environment
        nodecli = Nodes(self.env, verbose=True)
        nodes = nodecli.list()
        self.node_names = {node['metadata']['name']: node for node in nodes}

        with AWSClient(self.env) as awscli:
            response = awscli.ec2.describe_instances()
            instances = self.parse_instances(response)

            filtered_instances = list(filter(self.filter_instance, instances))
            for instance in filtered_instances:
                print()
                if instance.state == 'running' and instance.tags.get('Environment', 'Unknown') == self.env:
                    node = self.node_names.get(instance.dns_name, {})
                    labels = node.get('metadata', {}).get('labels', {})
                    spot = True if labels.get('kubernetes.io/lifecycle') == 'spot' else False
                    spotcolor = "green" if spot else "red"
                    roles = [key.split('/')[-1] for key, val in labels.items() if
                             key.startswith("node-role.kubernetes.io") and val == "true"]
                    kubeVersion = node.get('status', {}).get('nodeInfo', {}).get('kubeletVersion', 'UNKNOWN')

                    info_message(
                        f"Node was found both in AWS and K8s: \n\tNodeID: '{instance.dns_name}'\n\tRoles: [{','.join(roles)}]\n\tKubeVersion: {kubeVersion}\n\t" + colored(
                            f"SpotInstance: {spot}", spotcolor) + f"\n{instance}")
                    if confirm("Do you want to drain and delete this node?", default=True):
                        self.attempt_drain(nodecli, instance.dns_name)
                        self.attempt_delete(nodecli, instance.dns_name)
                        self.terminate_aws_instance(awscli, instance)
                        milestone_message(f"Node '{instance.dns_name}' was handled successfully...")
                        milestone_message(
                            "It might be a good idea to wait until pods are moved successfully to other nodes before terminating the next node.")
                    else:
                        milestone_message(f"Skipping: \n{instance}")

    @staticmethod
    def add_args(parser):
        parser.description = ReplaceK8sNodes.help()
        parser.add_argument("environment", help="Environment to remove nodes in.")

    @staticmethod
    def completion():
        return ([])
