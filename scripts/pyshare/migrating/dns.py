#!/usr/bin/env python3
import argparse
import subprocess
from ..ndla_boto3 import AWSClient
from ..ndla_utils import cd
from ..command import Command
from .. import ndla_settings as settings
import os


class MigrateDNS(Command):
    @staticmethod
    def help() -> str:
        return "This command fetches route53_dns.aws_route53_records from old prod state, and imports them in the new state."

    env: str | None = None

    old_tf_path = os.path.join(settings.config_path, "terraform/environment")
    new_tf_path = os.path.join(settings.config_path, "terraform/kubernetes/prod")

    def get_list(self) -> list[str]:
        with cd(self.old_tf_path):
            list = subprocess.check_output(["terraform", "state", "list"])
            return [
                i
                for i in str(list, "utf-8").splitlines()
                if "route53_dns.aws_route53_record" in i
            ]

    def start(self) -> None:
        with AWSClient("prod"):
            dns_list = self.get_list()
            for path in dns_list:
                rid = self.get_record_id(path)
                new_path = (
                    "module.legacy_records."
                    + path.split("route53_dns.")[-1].split("[")[0]
                )
                if rid:
                    if self.tf_import(new_path, rid) == 0:
                        if not self.remove_from_old_state(path):
                            print(f"Could not remove from old state '{path}'")
                    else:
                        print(f"Could not import '{path}'...")
                else:
                    print(f"Could not get id for '{path}'...")

    def remove_from_old_state(self, path: str) -> bool:
        with cd(self.old_tf_path):
            try:
                code = subprocess.call(["terraform", "state", "rm", f"{path}"])
            except Exception:
                code = 1

        return code == 0

    def get_record_id(self, path: str) -> str | None:
        with cd(self.old_tf_path):
            try:
                output_bytes: bytes = subprocess.check_output(
                    ["terraform", "state", "show", path]
                )
                output = str(output_bytes, "utf-8")
                ol = output.splitlines()
                output_list = [
                    x.strip().split('"')[1]
                    for x in ol
                    if "id" in x and "zone_id" not in x
                ]
            except Exception:
                output_list = []

            if len(output_list) == 1:
                return output_list[0]
            else:
                print(f"COULD NOT GET ID FOR PATH: {path}")
        return None

    def tf_import(self, name: str, resource_id: str) -> int:
        try:
            with cd(self.new_tf_path):
                code = subprocess.call(
                    ["terraform", "import", f"{name}", f"{resource_id}"]
                )
        except Exception:
            print("Something went wrong during import")
            code = 1
        return code

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = MigrateDNS.help()
        # parser.add_argument("environment", help="Environment to lock the database in.")
