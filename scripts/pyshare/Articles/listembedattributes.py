from argparse import ArgumentParser
from typing import Any, cast

from bs4 import Tag, ResultSet

from .QuerysearchSubCommand import QuerysearchSubCommand


class ListEmbedAttributes(QuerysearchSubCommand):
    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        QuerysearchSubCommand.add_args(parser)
        parser.add_argument("attribute", help="The attribute to list values for.")
        parser.add_argument(
            "query_string",
            nargs="?",
            help="A beautifulsoup query string. F.ex: \"embed[data-resource='footnote']\". For documentation, see: https://www.crummy.com/software/BeautifulSoup/bs4/doc/#css-selectors",
        )

    @staticmethod
    def help() -> str:
        return "List embed attribute values in articles."

    def start(self) -> None:
        found: dict[str, set[str]] = {}

        def match_callback(article: dict[Any, Any], res: ResultSet[Tag]) -> None:
            for matched in res:
                existing = found.get(self.args.attribute, set())
                val = matched[self.args.attribute]
                if val not in existing:
                    print(f"Encountered new value: '{val}'")
                    existing.add(cast(str, val))
                    found[self.args.attribute] = existing

        self._querysearch(self.args.query_string, match_callback)

        for attr in found:
            print(f"Found values for attribute '{attr}':")
            for val in found[attr]:
                print(f'  - "{val}"')

    @staticmethod
    def get_html_path_to_tag(match: Tag) -> str:
        res = [match.name] + [parent.name for parent in match.parents]
        string_path = ".".join(reversed(res[:-1]))  # exclude the top "[document]" tag
        return "'{}'".format(string_path)
