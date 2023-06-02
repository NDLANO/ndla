#!/usr/bin/env python3
import sys
import argparse

from .ndla_utils import autocomplete, check_deploy_branch
from .migrating.lock import DbLockCommand
from .migrating.db import MigrateDB
from .migrating.db_restore import RestoreDB
from .migrating.s3 import MigrateS3Command
from .migrating.dns import MigrateDNS
from .migrating.nodes import ReplaceK8sNodes
from .migrating.deployments import MigrateDeployments
from .migrating.reused_topics import ReusedTopicArticles
from .migrating.images import MigrateImages
from .migrating.audios import MigrateAudios
from .migrating.concepts import MigrateConcepts
from .migrating.articles import MigrateArticles
from .migrating.subject import MigrateSubject
from .migrating.learningpaths import MigrateLearningpaths
from .migrating.clone_subject import CloneSubject
from .migrating.subject_contenturi import SubjectContenturi
from .SubjectTopicFilters import SubjectTopicFilters
from .migrating.image_sizes import MigrateImageSizes
from .migrating.users import MigrateUsers
from .migrating.elasticsearch_config import MigrateElasticsearchConfig


def main(main_args):
    prog = "ndla migrate"
    available_commands = {
        "lock": DbLockCommand,
        "db": MigrateDB,
        "db-restore": RestoreDB,
        "s3": MigrateS3Command,
        "dns": MigrateDNS,
        "nodes": ReplaceK8sNodes,
        "deployments": MigrateDeployments,
        "reused-topics": ReusedTopicArticles,
        "images": MigrateImages,
        "audios": MigrateAudios,
        "concepts": MigrateConcepts,
        "articles": MigrateArticles,
        "learningpaths": MigrateLearningpaths,
        "subject": MigrateSubject,
        "clone_subject": CloneSubject,
        "filters": SubjectTopicFilters,
        "subject-contenturi": SubjectContenturi,
        "image-dimensions": MigrateImageSizes,
        "users": MigrateUsers,
        "elastic-config": MigrateElasticsearchConfig,
    }

    def parse_args(arguments):
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing migration related tasks. From old aws environments to k8s environments.",
            epilog="""Examples: 
            $ {prog} lock test -c audio-api -c image-api # Will lock databases for audio-api and image-api in test environment.
            $ {prog} db test local -c audio-api -c image-api # Will migrate databases for audio-api and image-api from test to local.
            $ {prog} deployments test staging -c audio-api -c image-api # Deploy the versions deployed in test to the staging environment.
            """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )

        subparser = parser.add_subparsers(
            title="subcommands",
            description="valid subcommands",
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

        print(' '.join(autocomplete(main_args[1:], available_values)))
        return
    else:
        check_deploy_branch()

    if chosen_command:
        c = chosen_command(args)
        return c.start()


if __name__ == '__main__':
    main(sys.argv[1:])
