#!/usr/bin/env python

import argparse
import sys
import glob
from os import path
from uuid import uuid4
from .importers import *
from .mapping import *
from .ndla_utils import autocomplete, check_deploy_branch, info_message


def main(main_args):
    importable_article_types = ArticleImporter.importable_article_types
    tasks = {
        "import_articles": ArticleImporter,
        "generate_error_report": ImportErrorReportGenerator,
        "import_images": ImageImporter,
        "import_audio": AudioImporter,
        "import_learningpaths": LearningpathImporter,
        "import_covers": ListingImporter,
        "taxonomy_mapping": TaxonomyMapping,
        "frontpage_import": FrontpageImporter,
        "import_schemas": SchemaImporter,
        "sky_spoling": CloudSpoling,
        "sky_mapping": CloudMapping
    }

    if '--complete' in main_args:
        print((' '.join(autocomplete(main_args[1:], {1: list(tasks.keys())}))))
        return

    else:
        check_deploy_branch()

    def parse_arguments():
        parser = argparse.ArgumentParser(description='Import all nodes in a subject')
        parser.add_argument("task", help="The task to perform (%s)" % (" or ".join(list(tasks.keys()))))
        parser.add_argument("environment", help="The target environment")

        group = parser.add_mutually_exclusive_group()
        group.add_argument("-t", "--type", help="The type of resources to import (fagstoff, oppgave, ...). Default is fagstoff")
        group.add_argument("-a", "--all", action="store_true", help="Import all node types (%s)" % (", ".join(importable_article_types)))

        parser.add_argument("-d", "--disable-mapping", action="store_true", help="Disable taxonomy mapping after article import")
        parser.add_argument("-T", "--theme", help="For importing a named theme")
        parser.add_argument("-o", "--only-map-imported", action="store_true", help="Only map taxonomy for imported nodes")
        parser.add_argument("-F", "--force-update-articles", action="store_true", help="Force update update articles")

        subject_or_file_or_id = parser.add_mutually_exclusive_group()
        subject_or_file_or_id.add_argument("-s", "--subject_id", help="The subject id to import")
        subject_or_file_or_id.add_argument("-f", "--file", help="Import nodes where IDS are located in a {C,T}SV file")
        subject_or_file_or_id.add_argument("-D", "--directory", help="Import articles from import schemas (*.tsv, *.csv) from a given directory")
        subject_or_file_or_id.add_argument("-r", "--reimport-all", action="store_true", help="Re-import all nodes already imported")
        subject_or_file_or_id.add_argument("-n", "--node_id", help="The node id to import")

        args = parser.parse_args(main_args[1:])

        if args.all:
            types_to_import = importable_article_types
        elif args.type:
            if args.type not in importable_article_types:
                print(("Unknown node type %s. Valid types are '%s'" % (args.type, ", ".join(importable_article_types))))
                sys.exit(1)
            types_to_import = [args.type]
        else:
            types_to_import = ArticleImporter.importable_article_types

        if args.task not in list(tasks.keys()):
            print(("Unknown task. Must be one of", list(tasks.keys())))
            sys.exit(1)

        if args.task == 'import_articles' and args.subject_id is None and args.file is None and args.node_id is None and not args.reimport_all and not args.directory:
            print("The task import_articles need the argument subject_id, file or node_id to be set")
            parser.print_usage()
            sys.exit(1)

        files = []
        if args.directory:
            if not path.isdir(args.directory):
                raise Exception("'{}' is not a directory".format(args.directory))
            files = glob.glob("{}/*.[tc]sv".format(args.directory))

        return {
            "task": tasks[args.task],
            "types_to_import": types_to_import,
            "env": args.environment,
            "subject_id": args.subject_id,
            "file": args.file,
            "reimport_all": args.reimport_all,
            "disable-mapping": args.disable_mapping,
            "only-map-imported": args.only_map_imported,
            "theme": args.theme,
            "node_id": args.node_id,
            "node-id-list": args.node_id.split(',') if args.node_id else [],
            "files": files,
            "force-update-articles": args.force_update_articles,
            "import-id": uuid4(),
        }

    settings = parse_arguments()
    info_message("import id id '{}'".format(settings["import-id"]))
    settings["task"](settings).start()
    sys.exit(0)


if __name__ == "__main__":
    main(sys.argv[1:])
