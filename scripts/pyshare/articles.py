import sys
import argparse
from . import ndla_utils
from .Articles.list_h5p import ListH5P
from .Articles.list_files import ListFiles
from .Articles.list_embeds import ListEmbeds
from .Articles.querysearch import QuerySearch
from .Articles.unpublished_field import UnpublishedField
from .Articles.partialpublish import PartialPublish
from .Articles.publish import Publish


def main(main_args):
    prog = "ndla articles"
    available_commands = {
        "listembeds": ListEmbeds,
        "listh5p": ListH5P,
        "listfiles": ListFiles,
        "querysearch": QuerySearch,
        "unpublishedfield": UnpublishedField,
        "partialpublish": PartialPublish,
        "publish": Publish
    }

    def parse_args(arguments):
        parser = argparse.ArgumentParser(
            prog=prog,
            description="scripts related to searching articles",
            epilog="""Examples: 
            $ {prog} querysearch test 'embed[data-resource=concept]' # Search for articles containing concept embeds in test environment.
            $ {prog} unpublishedfield test -f grepCodes -n unpublished-grep-codes.json # Generate a list of article-ids which have unpublished changes in the grepCodes field and store it to json file.
            """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )

        subparser = parser.add_subparsers(
            title="Available tasks",
            dest="command"
        )

        for subcommand, commandclass in available_commands.items():
            subcommandparser = subparser.add_parser(subcommand, help=commandclass.help())
            if "--complete" not in main_args:
                commandclass.add_args(subcommandparser)

        return parser.parse_known_args(arguments)

    args, unused_args = parse_args(main_args[1:])
    chosen_command = available_commands.get(args.command, None)

    if '--complete' in main_args:
        available_values = {1: list(available_commands.keys())}
        if chosen_command:
            command_list = chosen_command.completion()
            if command_list:
                available_values.update({i: v for i, v in enumerate(command_list, start=2)})

        print(' '.join(ndla_utils.autocomplete(main_args[1:], available_values)))
        return
    else:
        ndla_utils.check_deploy_branch()

    if chosen_command:
        c = chosen_command(args)
        return c.start()


if __name__ == '__main__':
    main(sys.argv[1:])
