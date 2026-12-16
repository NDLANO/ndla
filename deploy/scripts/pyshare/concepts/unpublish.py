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
            with open(self.file) as f:
                for line in f:
                    concept_id = line.strip()
                    result = searchApi.search_editorial(
                        embedResource="concept", embedId=concept_id
                    ).json()
                    if result.get("totalCount") == 0:
                        print(f"{concept_id}: Deleting concept")
                        try:
                            cli.update_status(int(concept_id), "UNPUBLISHED")
                            cli.update_status(int(concept_id), "ARCHIVED")
                        except Exception as e:  # noqa: BLE001
                            print(f"Failed to delete concept with id {concept_id}")
                            print(e)
                    else:
                        print(f"{concept_id}: Concept is in use and cannot be deleted")
        else:
            print("No file provided")

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="Environment to delete concepts in.")
        parser.add_argument(
            "--file",
            "-f",
            help="File containing ids to delete if not in use.",
        )
