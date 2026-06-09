import argparse
import os
from pathlib import Path
from typing import Any
import tempfile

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

    def write_certificate_secret(
        self, name: str, output_dir: str, secret_data: dict[Any, Any]
    ) -> None:
        for key, value in secret_data.items():
            file_path = os.path.join(output_dir, f"{name}-{key}")
            with open(file_path, "w+") as cert_file:
                cert_file.write(value)

    def start(self) -> None:
        self.cluster_name = "ndlalocal"
        env_name = f"k3d-{self.cluster_name}"
        secrets = Secrets(env_name)
        kg = secrets.get("kgateway-certificate", "kgateway-system")["data"]
        root = secrets.get("root-ca-secret", "cert-manager")["data"]
        tempdir = tempfile.mkdtemp()
        self.write_certificate_secret("kgateway", tempdir, kg)
        self.write_certificate_secret("root-ca", tempdir, root)
        print("Wrote certificate files to:", Path(tempdir).resolve())
