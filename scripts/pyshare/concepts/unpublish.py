from argparse import ArgumentParser, Namespace

from ..ApiClients.ConceptApiClient import ConceptApiClient
from ..ApiClients.SearchApiClient import SearchApiClient
from ..command import Command


class UnpublishConcepts(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)
        self.env: str = self.args.environment
        self.file: str = self.args.file

    def start(self) -> None:
        cli = ConceptApiClient(self.env)
        searchApi = SearchApiClient(self.env)
        if self.file:
            with open(self.file, "r") as f:
                for line in f:
                    concept_id = line.strip()
                    result = searchApi.search_editorial(
                        embedResource="concept", embedId=concept_id
                    ).json()
                    if result.get("totalCount") == 0:
                        print(f"Unpublishing concept with id {concept_id}")
                        try:
                            cli.update_status(int(concept_id), "UNPUBLISHED")
                            cli.update_status(int(concept_id), "ARCHIVED")
                        except Exception as e:
                            print(f"Failed to unpublish concept with id {concept_id}")
                            print(e)
                    else:
                        print(
                            f"Concept with id {concept_id} is in use and cannot be unpublished"
                        )
        else:
            print("No file provided")

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="Environment to unpublish concepts in.")
        parser.add_argument(
            "--file",
            "-f",
            help="File containing ids to unpublish if not in use.",
        )
