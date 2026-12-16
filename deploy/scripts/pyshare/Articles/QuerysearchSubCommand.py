import json
import os
import time
from argparse import ArgumentParser, Namespace
from collections.abc import Callable
from datetime import datetime
from itertools import groupby
from pathlib import Path
from typing import Any, TypeGuard, cast

from bs4 import BeautifulSoup, ResultSet, Tag

from ..ApiClients import ArticleApiInternClient, DraftApiInternClient
from ..command import Command
from ..ndla_settings import ndla_deploy_path, ndla_frontend_host
from ..ndla_utils import info_message


def transform_dict(d: dict[Any, Any], key: str) -> list[dict[Any, Any]]:
    """
    input = {"key": [1, 2], "url": "https://url.no"}
    transform_dict(input, "key") -> [{"key": 1, "url": "https://url.no"}, {"key": 2, "url": "https://url.no"}]
    """
    return [dict(list(d.items()) + [(key, v)]) for v in d[key]]


def _query_string_content(content: str, query: str) -> ResultSet[Tag]:
    return BeautifulSoup(content, "html.parser").select(query)


class QuerysearchSubCommand(Command):
    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="The target environment")
        parser.add_argument(
            "-v", "--verbose", action="store_true", help="Be more verbose"
        )
        parser.add_argument(
            "-d",
            "--drafts",
            action="store_true",
            help="Use draft-api instead of article-api when fetching embeds",
        )
        parser.add_argument(
            "-r",
            "--refetch",
            action="store_true",
            help="Force a refetch instead of using local cache",
        )

    def __init__(self, args: Namespace):
        super().__init__(args)

        self.env = args.environment
        self.type = "draft" if args.drafts else "article"
        self.verbose = args.verbose

    def _get_embeds(
        self, article: dict[Any, Any], embeds: list[Any], attribute: str
    ) -> dict[Any, Any] | None:
        def not_empty(x: str | None) -> TypeGuard[str]:
            return x not in [None, ""]

        urls = list(filter(not_empty, [x.attrs[attribute] for x in embeds]))
        if not urls:
            return None

        return {
            "embed_urls": ", ".join(urls),
            "article_url": "https://{}/article/{}".format(
                ndla_frontend_host(self.env), article["id"]
            ),
            "article_id": ["{}".format(article["id"])],
        }

    def _get_embed_list(self, query: str, attribute: str = "data-url") -> None:
        results = self._querysearch(query)
        urls = []
        for embeds, article in results:
            es = self._get_embeds(article, embeds, attribute)
            if not es:
                continue
            urls += transform_dict(es, "article_id")

        sorted_urls = sorted(urls, key=lambda x: x["article_id"])
        grouped_by_article = groupby(sorted_urls, lambda x: x["article_id"])

        for article_id, urls in grouped_by_article:  # type: ignore
            print(f"Artikkel: {article_id}")
            for url in urls:
                print("    {}".format(url["embed_urls"]))

    def query_search_articles_range(
        self,
        query_string: str,
        articles: list[dict[Any, Any]],
        callback: Callable[[dict[Any, Any], ResultSet[Tag]], None] | None,
    ) -> list[tuple[ResultSet[Tag], dict[Any, Any]]]:
        query_results = []
        for article in articles or []:
            res, article = self.query_search_article(query_string, article)
            if len(res) > 0:
                if callback:
                    callback(article, res)
                query_results += [(res, article)]
        return query_results

    def query_search_article(
        self, query_string: str, article: dict[Any, Any]
    ) -> tuple[ResultSet[Tag], dict[Any, Any]]:
        contents = [content["content"] for content in article["content"]]
        visual_element = [
            content.get("resource", "") for content in article.get("visualElement", [])
        ]
        res = _query_string_content("".join(contents + visual_element), query_string)
        return res, article

    def _get_cached_dump(self) -> list[dict[Any, Any]]:
        dump_filename = f"dump_cache_{self.env}_{self.type}.json"
        tmp_dir = os.path.join(ndla_deploy_path, ".tmp")
        Path(tmp_dir).mkdir(exist_ok=True)

        dumpfile = Path(os.path.join(tmp_dir, dump_filename))
        if dumpfile.exists() and not self.args.refetch:
            with dumpfile.open("r") as df:
                dump = json.load(df)
                dump_date = datetime.fromtimestamp(dump.get("timestamp"))
                info_message(
                    f"Article dump cache from {dump_date}, run with --refetch/-r to refetch the dump...",
                    bold=True,
                )
                return cast(list[dict[Any, Any]], dump["dump"])

        cli = (
            DraftApiInternClient(self.env)
            if self.args.drafts
            else ArticleApiInternClient(self.env)
        )
        dump = cli.get_entire_dump("article", 100)
        if dump is None:
            raise RuntimeError(f"Failed to fetch {self.type} dump from {self.env}")
        with dumpfile.open("w") as df:
            info_message(f"Saving dump of {len(dump)} {self.type}'s")
            json.dump(
                {
                    "timestamp": time.time(),
                    "type": self.type,
                    "environment": self.env,
                    "dump": dump,
                },
                df,
            )
        return cast(list[dict[Any, Any]], dump)

    def _querysearch(
        self,
        query_string: str,
        callback: Callable[[dict[Any, Any], ResultSet[Tag]], None] | None = None,
    ) -> list[tuple[ResultSet[Tag], dict[Any, Any]]]:
        dump = self._get_cached_dump()
        return self.query_search_articles_range(query_string, dump, callback)
