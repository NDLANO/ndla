#!/usr/bin/python
from argparse import ArgumentParser, Namespace

from .command import Command
from .ndla_boto3 import AWSClient
from .s3 import S3
from .sitemaps import Sitemap


def generate_sitemaps(args: Namespace) -> None:
    url_environment = args.environment.replace("_", "-")
    with AWSClient(args.environment) as aws_client:
        s3client = S3(aws_client, "{}.sitemap.ndla".format(url_environment))
        s = Sitemap(args.environment, args.dry_run, s3client)
        s.build_sitemaps_index()


class SitemapCmd(Command):
    def start(self) -> None:
        generate_sitemaps(self.args)

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="the target environment")
        parser.add_argument(
            "-d", "--dry-run", help="print sitemap to terminal", action="store_true"
        )

    @staticmethod
    def help() -> str:
        return "Generate sitemapfiles for a specified environment"
