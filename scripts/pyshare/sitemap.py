#!/usr/bin/python
from argparse import Namespace

from .command import Command
from .s3 import S3
from .sitemaps import Sitemap


def generate_sitemaps(args: Namespace):
    url_environment = args.environment.replace("_", "-")
    with S3("{}.sitemap.ndla".format(url_environment), args.environment) as s3client:
        s = Sitemap(args.environment, args.dry_run, s3client)
        s.build_sitemaps_index()


class SitemapCmd(Command):
    def start(self):
        generate_sitemaps(self.args)

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="the target environment")
        parser.add_argument(
            "-d", "--dry-run", help="print sitemap to terminal", action="store_true"
        )

    @staticmethod
    def help():
        return "Generate sitemapfiles for a specified environment"
