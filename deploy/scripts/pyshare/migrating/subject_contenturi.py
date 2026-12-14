import argparse
from argparse import Namespace
from typing import Any

from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..command import Command
from ..ndla_utils import info_message


class SubjectContenturi(Command):
    tax_mapping: dict[Any, Any] = {}

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.from_env: str = self.args.from_environment
        self.to_env: str = self.args.to_environment
        self.dump_cli = TaxonomyApiClient(self.from_env)
        self.upload_cli = TaxonomyApiClient(self.to_env)
        self.dry_run: bool = self.args.dry_run

    def start(self) -> None:
        self.migrate_subject_contenturi()

    def migrate_subject_contenturi(self) -> None:
        subjects = self.dump_cli.get_nodes(nodeType=["SUBJECT"]).json()
        for subject in subjects:
            existing = self.upload_cli.get_node(subject.get("id"))
            if existing.status_code == 404:
                info_message(f"Subject not found, skipping {subject.get('name')}")
            else:
                existing_subject = existing.json()
                if subject.get("contentUri") is not None and existing_subject.get(
                    "contentUri"
                ) != subject.get("contentUri"):
                    if self.dry_run:
                        info_message(
                            f"Updating subject {subject.get('name')} contentUri {subject.get('contentUri')}"
                        )
                    else:
                        info_message(
                            f"Updating subject {subject.get('name')} contentUri {subject.get('contentUri')}"
                        )
                        self.upload_cli.update_node(
                            subject.get("id"),
                            {
                                "name": subject.get("name"),
                                "contentUri": subject.get("contentUri"),
                            },
                        )

    @staticmethod
    def help() -> str:
        return "Migrate taxonomy subject contenturi between environments"

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = SubjectContenturi.help()
        parser.add_argument("from_environment", help="Environment to get subject from.")
        parser.add_argument("to_environment", help="Environment to update subject in.")
        parser.add_argument(
            "--dry-run",
            "-d",
            help="Dry run. Do not create elements in to_environment.",
            action="store_true",
        )
