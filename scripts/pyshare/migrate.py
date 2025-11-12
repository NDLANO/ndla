#!/usr/bin/env python3
import argparse

from .command import Command
from .migrating.lock import DbLockCommand
from .migrating.db import MigrateDB
from .migrating.db_restore import RestoreDB
from .migrating.s3 import MigrateS3Command
from .migrating.dns import MigrateDNS
from .migrating.nodes import ReplaceK8sNodes
from .migrating.deployments import MigrateDeployments
from .migrating.component_images import ExportComponentImages
from .migrating.reused_topics import ReusedTopicArticles
from .migrating.images import MigrateImages
from .migrating.audios import MigrateAudios
from .migrating.concepts import MigrateConcepts
from .migrating.articles import MigrateArticles
from .migrating.subject import MigrateSubject
from .migrating.learningpaths import MigrateLearningpaths
from .migrating.clone_subject import CloneSubject
from .migrating.subject_contenturi import SubjectContenturi
from .migrating.image_sizes import MigrateImageSizes
from .migrating.users import MigrateUsers
from .migrating.app_metadata import MigrateAppMetadata
from .migrating.glossimport import GlossImport
from .migrating.concept_convert import ConceptConvert
from .migrating.helm_keep_services import KeepHelmServices
from typing import Type


class Migrate(Command):
    available_commands: dict[str, Type[Command]] = {
        "lock": DbLockCommand,
        "db": MigrateDB,
        "db-restore": RestoreDB,
        "s3": MigrateS3Command,
        "dns": MigrateDNS,
        "nodes": ReplaceK8sNodes,
        "deployments": MigrateDeployments,
        "component-images": ExportComponentImages,
        "reused-topics": ReusedTopicArticles,
        "images": MigrateImages,
        "audios": MigrateAudios,
        "concepts": MigrateConcepts,
        "articles": MigrateArticles,
        "learningpaths": MigrateLearningpaths,
        "subject": MigrateSubject,
        "clone_subject": CloneSubject,
        "subject-contenturi": SubjectContenturi,
        "image-dimensions": MigrateImageSizes,
        "users": MigrateUsers,
        "app_metadata": MigrateAppMetadata,
        "gloss": GlossImport,
        "concept-convert": ConceptConvert,
        "helm-keep-services": KeepHelmServices,
    }

    def start(self) -> None:
        chosen_command = self.available_commands.get(self.args.subcommand, None)
        if chosen_command:
            c = chosen_command(self.args)
            c.start()

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Script performing migration related tasks. From old aws environments to k8s environments."
        parser.epilog = """Examples:
            $ {prog} lock test -c audio-api -c image-api # Will lock databases for audio-api and image-api in test environment.
            $ {prog} db test local -c audio-api -c image-api # Will migrate databases for audio-api and image-api from test to local.
            $ {prog} deployments test staging -c audio-api -c image-api # Deploy the versions deployed in test to the staging environment.
            """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands", description="valid subcommands", dest="subcommand"
        )

        for subcommand, commandclass in Migrate.available_commands.items():
            subcommandparser = subparser.add_parser(
                name=subcommand,
                help=commandclass.help(),
            )
            commandclass.add_args(subcommandparser)

    @staticmethod
    def help() -> str:
        return "Script performing migration related tasks."
