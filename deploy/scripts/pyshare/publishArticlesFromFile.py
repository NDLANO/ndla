import sys
from argparse import ArgumentParser

from .ApiClients import DraftApiClient
from .command import Command
from .ndla_utils import info_message, warning_message


class PublishArticlesFromFile(Command):
    def start(self) -> None:
        env = self.args.environment
        file_path = self.args.file_path

        client = DraftApiClient.DraftApiClient(env=env)
        with open(file_path) as file:
            for line in file:
                article_id = line.strip()
                response = client.publish_article(article_id, False)

                if response.ok:
                    info_message(
                        f"Article with ID {article_id} was successfully published"
                    )
                else:
                    warning_message(
                        f"Could not publish ID {article_id}. Failed with response: \n {response.text}"
                    )

        sys.exit(1)

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment")
        parser.add_argument("file_path")

    @staticmethod
    def help() -> str:
        return "Publish article ids in provided file"
