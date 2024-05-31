from argparse import Namespace, ArgumentParser
from typing import TypedDict

from ..command import Command
from ..ApiClients.DraftApiClient import DraftApiClient
from ..ndla_utils import error_message, warning_message, milestone_message
import json

PartialPublishPayload = TypedDict(
    "PartialPublishPayload", {"articleIds": list[int], "fields": list[str]}
)


class PartialPublish(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)

        self.env: str = args.environment
        self.draft_cli = DraftApiClient(self.env)

    def derive_payload_object(self) -> PartialPublishPayload | None:
        ids = self.args.id or []
        fields = self.args.field or []
        if self.args.filename:
            with open(self.args.filename, "r") as jf:
                file = json.load(jf)
                ids_from_file = file["articleIds"]
                fields_from_file = file["fields"]
                ids_are_not_ints = not isinstance(ids_from_file, list) and all(
                    isinstance(x, int) for x in ids_from_file
                )
                fields_are_not_strings = not isinstance(fields_from_file, list) and all(
                    isinstance(x, str) for x in fields_from_file
                )

                if ids_are_not_ints or fields_are_not_strings:
                    warning_message(
                        "JSON file did not contain object with list of ids or list of fields..."
                    )
                    return None
            ids.extend(ids_from_file)
            fields.extend(fields_from_file)
        return {"articleIds": list(set(ids)), "fields": list(set(fields))}

    def start(self) -> None:
        payload = self.derive_payload_object()
        if not payload:
            return

        if len(payload["articleIds"]) == 0 or len(payload["fields"]) == 0:
            error_message(
                "Either articleIds or fields are empty, can't update with empty arguments"
            )
            return

        res = self.draft_cli.partial_publish_articles(payload)
        code = res.status_code
        if code not in range(200, 300):
            error_message(
                f"Got status-code: '{code}' when partialpublishing ({res.text})..."
            )
            return

        milestone_message("Successfully published, got response:")
        print(json.dumps(res.json(), indent=2))

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="The target environment")
        parser.add_argument(
            "--filename",
            "-n",
            help="Json file containing an object with list of ids(articleIds) and list of fields(fields) to partial publish",
        )
        parser.add_argument(
            "--field",
            "-f",
            help="Fields to partial-publish, can be specified multiple times. Possible fields are: availability/grepCodes/license/metaDescription/tags",
            action="append",
        )
        parser.add_argument(
            "--id",
            "-i",
            help="Single id to partial publish. Can be specified multiple times",
            action="append",
            type=int,
        )

    @staticmethod
    def help() -> str:
        return "Partially publish provided articles."
