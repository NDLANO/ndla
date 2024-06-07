from argparse import ArgumentParser, Namespace

from ..ApiClients.ConceptApiClient import ConceptInternClient
from ..command import Command


class MigrateConcepts(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)
        self.env: str = self.args.environment
        self.force: bool = self.args.force

    def start(self) -> None:
        cli = ConceptInternClient(self.env)
        if not self.args.no_article_api:
            concept_resp = cli.do_concept_import(self.force)
            print(concept_resp.text)

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="Environment to migrate concepts in.")
        parser.add_argument(
            "--no-article-api",
            "-a",
            help="Skip importing from article-api",
            action="store_true",
        )
        parser.add_argument(
            "--force",
            "-f",
            help="Force overwrite if migrating id's already exist.",
            action="store_true",
        )
