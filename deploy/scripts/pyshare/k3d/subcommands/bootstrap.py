import argparse
import json
import os
import subprocess
import shutil
from typing import Any, cast

from ...command import Command
from ...ndla_utils import (
    info_message,
    fail_with_message,
    milestone_message,
)
from ...ndla_settings import ndla_deploy_path, tofu_live_dir


class Bootstrap(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Bootstrap k3d cluster"
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument(
            "--disable-http-port", action="store_true", help="Disable HTTP port 80"
        )
        parser.add_argument(
            "--disable-https-port", action="store_true", help="Disable HTTPS port 443"
        )

    @staticmethod
    def help() -> str:
        return "Initialize and bootstrap a k3d cluster that can be used for production-like local development"

    def fail_if_k3d_not_installed(self) -> None:
        if shutil.which("k3d") is None:
            fail_with_message(
                "k3d is not installed. Please install k3d before bootstrapping a k3d cluster. Visit https://k3d.io/#installation for installation instructions."
            )

    def list_clusters(self) -> list[dict[Any, Any]]:
        cluster_json_str = json.loads(
            subprocess.check_output(
                ["k3d", "cluster", "list", "--output", "json"], text=True
            )
        )

        return cast(list[dict[Any, Any]], cluster_json_str)

    def check_if_cluster_exists(self) -> bool:
        clusters = self.list_clusters()
        for cluster in clusters:
            if cluster["name"] == self.cluster_name:
                milestone_message(f"k3d cluster '{self.cluster_name}' already exists.")

                if cluster["serversRunning"] < 1:
                    info_message(
                        f"Cluster '{self.cluster_name}' is not running. Starting cluster..."
                    )
                    subprocess.run(
                        ["k3d", "cluster", "start", self.cluster_name], check=True
                    )
                return True
        return False

    def bootstrap_k3d_cluster(self) -> None:
        port_range = "31000-31040"
        enable_http = not self.args.disable_http_port
        enable_https = not self.args.disable_https_port
        resolv_conf_file = os.path.join(
            ndla_deploy_path, "scripts/pyshare/k3d/k3d-resolv.conf"
        )
        resolv_conf_args = [
            "--k3s-arg",
            "--kubelet-arg=resolv-conf=/etc/k3d-resolv.conf@server:*",
            "--volume",
            f"{resolv_conf_file}:/etc/k3d-resolv.conf@server:*",
        ]

        cmd = [
            "k3d",
            "cluster",
            "create",
            self.cluster_name,
            "--k3s-arg",
            "--disable=traefik@server:0",
        ]

        cmd.extend(resolv_conf_args)

        if enable_http:
            cmd.extend(["--port", "80:80@loadbalancer"])
        if enable_https:
            cmd.extend(["--port", "443:443@loadbalancer"])
        if port_range:
            cmd.extend(["--port", f"{port_range}:{port_range}@server:0"])

        info_message(f"Bootstrapping with command: '{' '.join(cmd)}'")
        subprocess.run(cmd, check=True)
        milestone_message(f"k3d cluster '{self.cluster_name}' created successfully.")

    def write_kubeconfig(self) -> None:
        kubeconfig_path = os.path.join(tofu_live_dir, "local/kubernetes/.kubeconfig")
        info_message(f"Writing kubeconfig to '{kubeconfig_path}'...")
        kubeconfig = subprocess.check_output(
            ["k3d", "kubeconfig", "get", self.cluster_name], text=True
        )
        with open(kubeconfig_path, "w") as f:
            f.write(kubeconfig)
        milestone_message(f"Kubeconfig written to '{kubeconfig_path}'.")

    def start(self) -> None:
        self.cluster_name = "ndlalocal"
        self.fail_if_k3d_not_installed()
        if not self.check_if_cluster_exists():
            info_message("Bootstrapping k3d cluster...")
            self.bootstrap_k3d_cluster()
        self.write_kubeconfig()
