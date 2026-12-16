import argparse
import os
import tempfile
from pathlib import Path

from ...command import Command
from ...kubectl import Secrets


class ExportCertificates(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Export self signed certificates from k3d cluster, so they can be trusted by the host machine."
        parser.formatter_class = argparse.RawDescriptionHelpFormatter

    @staticmethod
    def help() -> str:
        return "Export self signed certificates from k3d cluster, so they can be trusted by the host machine."

    def start(self) -> None:
        self.cluster_name = "ndlalocal"
        env_name = f"k3d-{self.cluster_name}"
        secrets = Secrets(env_name)

        root_ca_secret_data = secrets.get("root-ca-secret", "cert-manager").get("data")
        if root_ca_secret_data is None:
            raise ValueError("Missing 'data' in 'root-ca-secret'")

        root_ca = root_ca_secret_data.get("ca.crt")
        if root_ca is None:
            raise ValueError("Missing 'ca.crt' in 'root-ca-secret' data")

        tempdir = tempfile.mkdtemp()
        root_ca_path = os.path.join(tempdir, "ca.crt")
        with open(root_ca_path, "w+") as f:
            f.write(root_ca)

        print("Wrote root certificate to:", Path(root_ca_path).resolve())
