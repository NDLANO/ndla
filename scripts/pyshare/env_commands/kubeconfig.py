#!/usr/bin/env python3

import os
import subprocess
from argparse import ArgumentParser

from ..command import Command
from ..helm import Helm
from ..ndla_boto3 import AWSClient
from ..ndla_utils import error_message
from shutil import which


def environment_is_good() -> bool:
    required_programs = ["aws", "kubectl", "aws-iam-authenticator", "helm"]
    missing_programs = [
        program for program in required_programs if which(program) is None
    ]

    is_missing_programs = len(missing_programs) > 0
    if is_missing_programs:
        error_message(
            f"Missing program(s) need to be installed: {', '.join(missing_programs)}"
        )
        return False

    return True


class KubeConfig(Command):
    @staticmethod
    def help() -> str:
        return "Sets up your kubeconfig for use with kubectl and helm. Requires awscli > 2."

    @staticmethod
    def example(prog: str) -> str:
        return f"$ {prog}"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = KubeConfig.help()
        parser.add_argument(
            "environment",
            nargs="*",
            help="Environments to generate config for, can be specified multiple times",
        )

    def handle_kubeconfigs(self) -> None:
        # The last added context will become the default, lets just end with test
        if self.args.environment:
            envs = self.args.environment
        else:
            envs = ["prod", "staging", "test"]

        for env in envs:
            self.handle_kubeconfig(env)

    def handle_kubeconfig(self, env: str) -> None:
        with AWSClient(env) as client:
            # NOTE: A slightly more robust approach could be to either query the
            #       aws api, or terraform state to extract the cluster-name
            #       but this is the fastest :^)
            eks_cluster_name = f"{env}-eks-cluster-new"

            subprocess.call(
                [
                    "aws",
                    "eks",
                    "update-kubeconfig",
                    "--name",
                    eks_cluster_name,
                    "--alias",
                    env,
                ],
                env={**os.environ, **client.env_vars},
            )

    def add_helm_repository(self) -> None:
        helm_cli = Helm("test")
        helm_cli.add_repositories_if_missing()

    def add_helm_push_plugin(self) -> None:
        helm_cli = Helm("test")
        helm_cli.add_push_plugin_if_missing()

    def start(self) -> None:
        if not environment_is_good():
            return
        self.handle_kubeconfigs()
        self.add_helm_push_plugin()
        self.add_helm_repository()
