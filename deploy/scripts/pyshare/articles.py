import argparse
from typing import ClassVar

from .Articles.archive import Archive
from .Articles.cleancache import CleanCache
from .Articles.list_embeds import ListEmbeds
from .Articles.list_files import ListFiles
from .Articles.list_h5p import ListH5P
from .Articles.listembedattributes import ListEmbedAttributes
from .Articles.partialpublish import PartialPublish
from .Articles.publish import Publish
from .Articles.querysearch import QuerySearch
from .Articles.unpublished_field import UnpublishedField
from .command import Command


class Articles(Command):
    available_commands: ClassVar[dict[str, type[Command]]] = {
        "listembeds": ListEmbeds,
        "listh5p": ListH5P,
        "listfiles": ListFiles,
        "querysearch": QuerySearch,
        "list-embed-attribute": ListEmbedAttributes,
        "unpublishedfield": UnpublishedField,
        "partialpublish": PartialPublish,
        "publish": Publish,
        "cleancache": CleanCache,
        "archive": Archive,
    }

    def start(self) -> None:
        chosen_command = self.available_commands.get(self.args.articlessubcommand, None)
        if chosen_command:
            c = chosen_command(self.args)
            return c.start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "scripts related to searching articles"
        parser.epilog = f"""Examples:
    $ {parser.prog} querysearch test 'embed[data-resource=concept]' # Search for articles containing concept embeds in test environment.
    $ {parser.prog} unpublishedfield test -f grepCodes -n unpublished-grep-codes.json # Generate a list of article-ids which have unpublished changes in the grepCodes field and store it to json file.
    $ {parser.prog} articles list-embed-attribute prod "data-size" "ndlaembed[data-resource='image']" # Generate a list of unique values for the data-size attribute in image embeds in the prod environment.
            """
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="Available tasks", dest="articlessubcommand"
        )

        for command_name, command in Articles.available_commands.items():
            subcmd_parser = subparser.add_parser(command_name, help=command.help())
            command.add_args(subcmd_parser)

    @staticmethod
    def help() -> str:
        return "scripts related to searching articles"
