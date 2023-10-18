#!/usr/bin/env python
# coding:utf-8

import argparse

from ..command import Command
from .subcommands.build import BuildIndex


class Index(Command):
    class DeleteIndexes(BuildIndex):
        delete = True

    available_commands = {
        "build": BuildIndex,
        "delete_all": DeleteIndexes
    }

    def start(self):
        chosen_command = self.available_commands.get(self.args.subcommand, None)
        if chosen_command:
            c = chosen_command(self.args)
            return c.start()

    @staticmethod
    def add_args(parser):
        parser.description = "Script performing index/elasticsearch related tasks."
        parser.epilog = """Examples: 
            """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawTextHelpFormatter

        subparser = parser.add_subparsers(
            title="subcommands",
            description="valid subcommands",
            dest="subcommand"
        )

        for subcommand, commandclass in Index.available_commands.items():
            subcommandparser = subparser.add_parser(subcommand, help=commandclass.help())
            commandclass.add_args(subcommandparser)

    @staticmethod
    def help():
        return "Index all resources of a component for the given environment."
