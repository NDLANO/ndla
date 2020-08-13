from .SubCommand import SubCommand
from ..ApiClients.DraftApiClient import DraftApiClient
from ..ndla_utils import error_message, warning_message, milestone_message, confirm
import json


class PartialPublish(SubCommand):

    def __init__(self, args):
        super().__init__(args)

        self.env = args.environment
        self.draft_cli = DraftApiClient(self.env)

    def derive_ids(self):
        ids = self.args.id or []
        if self.args.filename:
            with open(self.args.filename, 'r') as jf:
                ids_from_file = json.load(jf)
                if type(ids_from_file) != list and all(isinstance(x, int) for x in ids_from_file):
                    warning_message("JSON file did not contain list of ids...")
                    return
            ids.extend(ids_from_file)
        return list(set(ids))

    def start(self):
        ids_to_partialpublish = self.derive_ids()
        res = self.draft_cli.partial_publish_articles(ids_to_partialpublish)
        code = res.status_code
        if code not in range(200, 300):
            error_message(f"Got status-code: '{code}' when partialpublishing ({res.text})...")
            return

        milestone_message("Successfully published, got response:")
        print(json.dumps(res.json(), indent=2))

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("--filename", "-n", help="Json file containing a list of ids to partial publish")
        parser.add_argument(
            "--id",
            "-i",
            help="Single id to partial publish. Can be specified multiple times",
            action="append",
            type=int
        )

    @staticmethod
    def help():
        return "Partially publish provided articles."
