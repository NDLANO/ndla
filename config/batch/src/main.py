#!/usr/bin/env python3

import argparse
import sys
import glob
from os import path
from .importers import SchemaImporter

def main():
    def parse_arguments():
        parser = argparse.ArgumentParser(description='Import all nodes in a subject')

        parser.add_argument("-d", "--disable-mapping", action="store_true", help="Disable taxonomy mapping after article import")
        parser.add_argument("-o", "--only-map-imported", action="store_true", help="Only map taxonomy for imported nodes")
        parser.add_argument("-F", "--force-update-articles", action="store_true", help="Force update update articles")

        parser.add_argument("-D", "--directory", help="Import articles from import schemas (*.tsv, *.csv) from a given directory")

        args = parser.parse_args(sys.argv[1:])

        files = []
        directory = args.directory or "."
        print(("dir:", directory))
        if not path.isdir(directory):
            raise Exception("'{}' is not a directory".format(directory))
        files = glob.glob("{}/*.[tc]sv".format(directory))

        return {
            "task": SchemaImporter,
            "disable-mapping": args.disable_mapping,
            "only-map-imported": args.only_map_imported,
            "files": files,
            "force-update-articles": args.force_update_articles
        }

    settings = parse_arguments()
    settings["task"](settings).start()
    sys.exit(0)


if __name__ == "__main__":
    main()
