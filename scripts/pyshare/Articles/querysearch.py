from argparse import ArgumentParser
from typing import Any
import textwrap

from bs4 import Tag

from .QuerysearchSubCommand import QuerysearchSubCommand


class QuerySearch(QuerysearchSubCommand):
    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        QuerysearchSubCommand.add_args(parser)
        parser.add_argument(
            "query_string",
            help="A beautifulsoup query string. F.ex: \"embed[data-resource='footnote']\". For documentation, see: https://www.crummy.com/software/BeautifulSoup/bs4/doc/#css-selectors",
        )
        parser.add_argument(
            "--pretty", "-p", action="store_true", help="Pretty print the html"
        )

    @staticmethod
    def help() -> str:
        return "Search articles in environment with css selector. (see: https://www.crummy.com/software/BeautifulSoup/bs4/doc/#css-selectors)."

    def start(self) -> None:
        if self.args.pretty:

            def print_cb(article: dict[Any, Any], res: Any) -> None:
                print("Matched in article with id {}:".format(article["id"]))
                for match in res:
                    print("---")
                    indented = textwrap.indent(match.prettify(), prefix="  ")
                    print(indented)
                print("----")
        elif self.verbose:

            def print_cb(article: dict[Any, Any], res: Any) -> None:
                print("Matched in article with id {}: {}".format(article["id"], res))

        else:

            def print_cb(article: dict[Any, Any], res: Any) -> None:
                paths = ", ".join(map(self.get_html_path_to_tag, res))
                print(
                    "Found {} match(es) in {} article with id {}: {}".format(
                        len(res), article["articleType"], article["id"], paths
                    )
                )

        self._querysearch(self.args.query_string, print_cb)

    @staticmethod
    def get_html_path_to_tag(match: Tag) -> str:
        res = [match.name] + [parent.name for parent in match.parents]
        string_path = ".".join(reversed(res[:-1]))  # exclude the top "[document]" tag
        return "'{}'".format(string_path)
