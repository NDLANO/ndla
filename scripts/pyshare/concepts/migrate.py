from ndla_utils import env_folders
from .ConceptCommand import ConceptCommand
from ..ApiClients.ConceptApiClient import ConceptInternClient


class MigrateConcepts(ConceptCommand):
    env = None
    force = False

    def start(self):
        self.env = self.args.environment
        self.force = self.args.force

        cli = ConceptInternClient(self.env)
        if not self.args.no_article_api:
            concept_resp = cli.do_concept_import(self.force)
            print(concept_resp.text)

        if not self.args.no_listing_api:
            listing_resp = cli.do_listing_import(self.force)
            print(listing_resp.text)

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="Environment to migrate concepts in.")
        parser.add_argument("--no-article-api", "-a", help="Skip importing from article-api", action="store_true")
        parser.add_argument("--no-listing-api", "-l", help="Skip importing from listing-api", action="store_true")
        parser.add_argument("--force", "-f", help="Force overwrite if migrating id's already exist.", action="store_true")

    @staticmethod
    def completion():
        return (
            env_folders()
        )
