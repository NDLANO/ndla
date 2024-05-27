import sys

from .command import Command
from .ApiClients import DraftApiClient
from .ndla_utils import warning_message, info_message


class PublishArticlesFromFile(Command):
    def start(self):
        env = self.args.environment
        file_path = self.args.file_path
        file = open(file_path, "r")

        client = DraftApiClient.DraftApiClient(env=env)
        for line in file:
            article_id = line.strip()
            response = client.publish_article(article_id, False)

            if response.ok:
                info_message(f"Article with ID {article_id} was successfully published")
            else:
                warning_message(
                    f"Could not publish ID {article_id}. Failed with response: \n {response.text}"
                )

        sys.exit(1)

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment")
        parser.add_argument("file_path")

    @staticmethod
    def help():
        return "Publish article ids in provided file"
