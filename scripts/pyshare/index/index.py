#!/usr/bin/env python
# coding:utf-8

import argparse

from ..command import Command
from .subcommands.build import BuildIndex
from .subcommands.delete import DeleteIndexes
from .subcommands.update_replicas import UpdateReplicas


class Index(Command):

    available_commands = {
        "build": BuildIndex,
        "delete": DeleteIndexes,
        "update-replicas": UpdateReplicas,
    }

    def start(self):
        chosen_command = self.available_commands.get(self.args.subcommand, None)
        if chosen_command:
            c = chosen_command(self.args)
            return c.start()

    @staticmethod
    def add_args(parser):
        parser.description = "Perform index/elasticsearch related tasks."
        parser.epilog = """Examples: 
            """.format(
            prog=parser.prog
        )
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands", description="valid subcommands", dest="subcommand"
        )

        for subcommand, commandclass in Index.available_commands.items():
            subcommandparser = subparser.add_parser(
                subcommand, help=commandclass.help()
            )
            commandclass.add_args(subcommandparser)

    @staticmethod
    def help():
        return "Perform index/elasticsearch related tasks."
