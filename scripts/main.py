#!/usr/bin/env python3
# PYTHON_ARGCOMPLETE_OK
import argparse
import argcomplete

from pyshare.ndla_utils import check_deploy_branch
from pyshare.articles import Articles
from pyshare.auth import Auth
from pyshare.aws import Aws
from pyshare.benchmark import Benchmark
from pyshare.index.index import Index
from pyshare.command import Command
from pyshare.deploy import Deploy
from pyshare.diff import Diff
from pyshare.env import Env
from pyshare.forward import Forward
from pyshare.link import Link
from pyshare.melody import Melody
from pyshare.migrate import Migrate
from pyshare.migrate_concepts import Concepts
from pyshare.disable_brightcove import DisableBrightcove
from pyshare.populate_brightcove import PopulateBrightcove
from pyshare.publishArticlesFromFile import PublishArticlesFromFile
from pyshare.release import Release
from pyshare.remote_secrets import RemoteSecrets
from pyshare.sitemap import SitemapCmd
from pyshare.ssh import SSH
from pyshare.roll_nodes import RollNodes
from pyshare.kong_gateway import Kong
from pyshare.logs.logs import Logs


def main() -> None:
    available_commands: dict[str, type[Command]] = {
        "articles": Articles,
        "auth": Auth,
        "aws": Aws,
        "benchmark": Benchmark,
        "concepts": Concepts,
        "deploy": Deploy,
        "diff": Diff,
        "env": Env,
        "filepublish": PublishArticlesFromFile,
        "forward": Forward,
        "index": Index,
        "link": Link,
        "melody": Melody,
        "migrate": Migrate,
        "disablebrightcove": DisableBrightcove,
        "populatebrightcove": PopulateBrightcove,
        "release": Release,
        "secrets": RemoteSecrets,
        "sitemap": SitemapCmd,
        "ssh": SSH,
        "roll": RollNodes,
        "kong": Kong,
        "logs": Logs,
    }

    parser = argparse.ArgumentParser(
        prog="ndla",
        description="CLI to manage NDLA project.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparser = parser.add_subparsers(
        title="subcommands",
        description="valid subcommands",
        dest="command",
    )

    for command_name, command in available_commands.items():
        subcmd_parser = subparser.add_parser(command_name, help=command.help())
        command.add_args(subcmd_parser)

    argcomplete.autocomplete(parser)

    parsed = parser.parse_known_args()
    args, unknown_args = parsed

    check_deploy_branch(args)

    chosen_command = available_commands.get(args.command, None)
    if chosen_command:
        c = chosen_command(args)
        return c.start()

    parser.print_help()
    return


if __name__ == "__main__":
    main()
