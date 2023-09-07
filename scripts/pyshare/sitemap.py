#!/usr/bin/python

from .command import Command
from .sitemaps import Sitemap


def generate_sitemaps(args):
    s = Sitemap(args.environment, args.dry_run)
    s.build_sitemaps_index()


class SitemapCmd(Command):
    def start(self):
        generate_sitemaps(self.args)

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="the target environment")
        parser.add_argument("-d", "--dry-run", help="print sitemap to terminal", action="store_true")

    @staticmethod
    def help():
        return "Generate sitemapfiles for a specified environment"
