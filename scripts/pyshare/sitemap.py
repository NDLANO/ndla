#!/usr/bin/python

import sys
import argparse
from sitemaps import Sitemap
from ndla_utils import env_folders, autocomplete, check_deploy_branch


def generate_sitemaps(args):
    s = Sitemap(args.environment, args.dry_run)
    s.build_sitemaps_index()


def main(args):
    if '--complete' in args:
        def _env_folders():
            return filter(lambda x: x != "local", env_folders())

        print ' '.join(autocomplete(args[1:], {1: _env_folders()}))
        return 0

    else:
        check_deploy_branch()

    parser = argparse.ArgumentParser()
    parser.add_argument("environment", help="the target environment")
    parser.add_argument("-d", "--dry-run", help="print sitemap to terminal", action="store_true")

    args = parser.parse_args()

    generate_sitemaps(args)


if __name__ == "__main__":
    main(sys.argv[1:])

