from argparse import Namespace, ArgumentParser

from ..command import Command
from ..ApiClients.DraftApiClient import DraftApiClient
from ..ndla_utils import warning_message, milestone_message
import json


class Publish(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)

        self.env: str = args.environment
        self.draft_cli = DraftApiClient(self.env)

    def derive_ids(self) -> list[int] | None:
        ids: list[int] = self.args.id or []
        if self.args.filename:
            with open(self.args.filename, "r") as jf:
                ids_from_file = json.load(jf)
                if not isinstance(ids_from_file, list) and all(
                    isinstance(x, int) for x in ids_from_file
                ):
                    warning_message("JSON file did not contain list of ids...")
                    return None
            ids.extend(ids_from_file)
        return list(set(ids))

    def start(self) -> None:
        ids_to_publish = self.derive_ids()
        for id_to_publish in ids_to_publish or []:
            res = self.draft_cli.publish_article(id_to_publish, False)
            code = res.status_code
            if code == 400:
                # Validation error try with lax validation
                res = self.draft_cli.publish_article(id_to_publish)
                code = res.status_code
            if code not in range(200, 300):
                warning_message(
                    f"Got status-code: '{code}' when publishing {id_to_publish}: ({res.text})..."
                )
            else:
                milestone_message(f"Successfully published article {id_to_publish}")

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="The target environment")
        parser.add_argument(
            "--filename", "-n", help="Json file containing a list of ids to publish"
        )
        parser.add_argument(
            "--id",
            "-i",
            help="Single id to publish. Can be specified multiple times",
            action="append",
            type=int,
        )

    @staticmethod
    def help() -> str:
        return "Publish provided articles."
