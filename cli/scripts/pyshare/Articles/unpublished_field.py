import json
from argparse import ArgumentParser, Namespace
from typing import Any, cast

from ..ApiClients import ArticleApiInternClient, DraftApiInternClient
from ..command import Command
from ..ndla_utils import confirm, milestone_message, warning_message


class UnpublishedField(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)

        self.env: str = args.environment
        self.fields_to_compare = self.args.field

        self.article_cli = ArticleApiInternClient(self.env)
        self.draft_cli = DraftApiInternClient(self.env)

    def compare_dumps(
        self,
        draft: dict[Any, Any],
        published: dict[Any, Any],
        fields_to_compare: list[str],
    ) -> bool:
        dump_unchanged = True

        for field in fields_to_compare:
            draft_field = (draft or {}).get(field)
            published_field = (published or {}).get(field)

            if not draft_field and not published_field:
                continue

            draft_serialized = json.dumps(draft_field, sort_keys=True)
            published_serialized = json.dumps(published_field, sort_keys=True)

            is_different = draft_serialized != published_serialized

            if is_different:
                print(
                    f"Field '{field}' was different for id '{draft.get('id')}' -> '{draft_serialized}' != '{published_serialized}'"
                )
                dump_unchanged = False
        return dump_unchanged

    def start(self) -> None:
        filename = self.args.filename
        if not filename:
            warning_message("No filename provided, will not save ids on finish...")
            if not confirm("Continue anyway?"):
                return

        # Article field is named copyright but we want to partially-publish the license, hence the swap
        fields_to_compare = self.fields_to_compare[:]
        if "license" in fields_to_compare:
            fields_to_compare.remove("license")
            fields_to_compare.append("copyright")

        draft_dumps = self.draft_cli.get_sorted_dump(page_size=100)
        published_dumps = self.article_cli.get_sorted_dump(page_size=100)

        published_dumps_dict = {x["id"]: x for x in published_dumps}

        ids_with_mismatch = []

        for draft in draft_dumps:
            published_draft = cast(
                dict[Any, Any], published_dumps_dict.get(draft["id"])
            )
            res = self.compare_dumps(draft, published_draft, fields_to_compare)
            if not res:
                ids_with_mismatch.append(draft["id"])

        if filename:
            save_data = {
                "articleIds": ids_with_mismatch,
                "fields": self.fields_to_compare,
            }
            with open(filename, "w") as jf:
                json.dump(save_data, jf)
                milestone_message(
                    f"Saved ids with unpublished changes for '{','.join(self.fields_to_compare)}' to {filename}!"
                )

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="The target environment")
        parser.add_argument(
            "--field",
            "-f",
            help="Fields to compare, can be specified multiple times. Possible fields are: availability/grepCodes/license/metaDescription/tags",
            action="append",
        )
        parser.add_argument(
            "--filename", "-n", help="Filename to save ids to in a json list"
        )

    @staticmethod
    def help() -> str:
        return "Generate a list of articles with unpublished changes in the specified field."
