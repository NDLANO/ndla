from .ConceptCommand import ConceptCommand
from ..ApiClients.ConceptApiClient import ConceptInternClient


class MigrateConcepts(ConceptCommand):
    env = None
    force = False

    def start(self):
        self.env = self.args.environment
        self.force = self.args.force

        cli = ConceptInternClient(self.env)
        resp = cli.do_import(self.force)
        print(resp.text)

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="Environment to migrate concepts in.")
        parser.add_argument("--force", "-f", help="Force overwrite if migrating id's already exist.", action="store_true")

    @staticmethod
    def completion():
        return (
            [],  # Auto-completing environment is difficult
        )
