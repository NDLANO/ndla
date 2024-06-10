import argparse
import datetime
from argparse import Namespace
from typing import Any, Callable, cast

from typing_extensions import Self

from ..ApiClients.DraftApiClient import DraftApiClient
from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..command import Command
from ..ndla_utils import milestone_message, error_message, info_message


class ReusedTopicLogging:
    logfile = None
    enable_logging = None
    env = None

    def log(
        self, msg: Any, print_function: Callable[[Any], None] = info_message
    ) -> None:
        print_function(msg)
        if self.enable_logging:
            try:
                self.logfile.write(msg + "\n")
            except (IOError, AttributeError):
                error_message("Could not write to logfile.")

    def __init__(self, env: str, filename: str, enable_logging: bool):
        self.filename = filename
        self.enable_logging = enable_logging
        self.env = env

    def __enter__(self) -> Self:
        if self.enable_logging:
            log_filename = (
                self.filename
                or f'reused-articles-{self.env}-{datetime.datetime.now().strftime("%d%m%Y-%H%M")}.txt'
            )
            info_message(f"Logging to file: '{log_filename}'")
            self.logfile = open(log_filename, "w")
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if self.logfile:
            self.logfile.close()


class ReusedTopicArticles(Command):
    @staticmethod
    def help() -> str:
        return "Copy all articles and update taxonomy for all articles that are shared among taxonomy-topics."

    def get_reused_articles(self) -> dict[str, list[Any]]:
        topics_by_contenturi: dict[str, list[Any]] = {}

        for topic in self.taxonomy_client.get_nodes(nodeType=["TOPIC"]).json():
            content_uri = topic.get("contentUri")
            if content_uri:
                topics_by_contenturi[content_uri] = topics_by_contenturi.get(
                    content_uri, []
                ) + [topic]

        articles_used_multiple_places = {
            content_uri: topics
            for content_uri, topics in topics_by_contenturi.items()
            if len(topics) > 1
        }
        return articles_used_multiple_places

    def handle_article(self, article_urn: str, topics: list[Any]) -> None:
        article_id = article_urn.split(":")[-1]

        for idx, topic in enumerate(topics):
            if idx != 0:  # Skip first topic since that can keep original.
                if not self.args.dry_run:
                    copied_article_id = self.clone_and_publish_article(int(article_id))
                    if not copied_article_id:
                        self.logger.log(
                            f"Could not clone '{article_urn}' to use for '{topic.get('id')}'",
                            error_message,
                        )
                        continue

                    self.logger.log(
                        f"Cloned article '{article_id}', with new id: '{copied_article_id}'",
                        milestone_message,
                    )
                else:
                    self.logger.log(
                        f"Dry run: Would clone article '{article_id}'",
                        milestone_message,
                    )

                if not self.args.dry_run:
                    taxonomy_res = self.taxonomy_client.update_node(
                        topic.get("id"),
                        {**topic, "contentUri": f"urn:article:{copied_article_id}"},
                    )

                    if taxonomy_res.status_code not in range(200, 300):
                        self.logger.log(
                            f"Could not update contentUri of '{topic.get('id')}'",
                            error_message,
                        )
                        continue

                    self.logger.log(
                        f"Updated contentUri of '{topic.get('id')}' to copied article '{copied_article_id}' (Originally '{article_id}')",
                        milestone_message,
                    )
                else:
                    self.logger.log(
                        f"Dry run: Would update contentUri of '{topic.get('id')}' to copied article of '{article_id}'",
                        milestone_message,
                    )

    def clone_and_publish_article(self, article_id: int) -> int | None:
        cloned_res = self.draft_client.copy_article(article_id)
        if cloned_res.status_code not in range(200, 300):
            self.logger.log(
                f"Got status: '{cloned_res.status_code}' and body '{cloned_res.text}' when cloning article {article_id}.",
                error_message,
            )
            return None

        copied_article_id = cast(int, cloned_res.json()["id"])

        published_res = self.draft_client.publish_article(copied_article_id)
        if published_res.status_code not in range(200, 300):
            self.logger.log(
                f"Got status: '{published_res.status_code}' and body '{published_res.text}' when publishing cloned article '{copied_article_id}' (Originally '{article_id}').",
                error_message,
            )
            return None

        return copied_article_id

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.env = self.args.environment
        self.taxonomy_client = TaxonomyApiClient(self.env)
        self.draft_client = DraftApiClient(self.env)

    def start(self) -> None:
        with ReusedTopicLogging(
            self.env, self.args.file, not self.args.no_file
        ) as self.logger:
            reused_articles = self.get_reused_articles()
            for article_urn, topics in reused_articles.items():
                self.handle_article(article_urn, topics)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = ReusedTopicArticles.help()
        parser.add_argument(
            "environment",
            help="Environment to migrate reused topic articles articles in.",
        )
        parser.add_argument(
            "--dry-run", "-d", help="Don't modify anything", action="store_true"
        )
        parser.add_argument(
            "--no-file", "-n", help="Disable logging to file.", action="store_true"
        )
        parser.add_argument(
            "--file",
            "-f",
            help="File to log to. Default is 'reused-articles-{env}-{date}.txt' in current directory.",
        )
