#!/usr/bin/env python

import argparse
import sys
from .ndla_utils import autocomplete, check_deploy_branch
from .benchmarks import ImageScaling, ArticleSearch, Locust


def main(main_args):
    tasks = {
        "imagescaling": ImageScaling,
        "articlesearch": ArticleSearch,
        "locust": Locust
    }

    if '--complete' in main_args:
        print((' '.join(autocomplete(main_args[1:], {1: list(tasks.keys())}))))
        return

    else:
        check_deploy_branch()

    def parse_arguments():
        parser = argparse.ArgumentParser(description='Benchmark ndla services')
        parser.add_argument("task", help="The task to perform (%s)" % (" or ".join(list(tasks.keys()))))
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("-v", "--verbose", action="store_true", help="More verbose logging")

        group = parser.add_mutually_exclusive_group()
        group.add_argument("-t", "--threads", type=int, help="The number of threads to use")
        group.add_argument("-r", "--requests-per-second", type=int, help="""The number of requests to send per second.
                                                                            This can be overridden with specifying a
                                                                            file called 'rps' with only an integer in
                                                                            the same folder as the command is executed.
                                                                            """)

        args = parser.parse_args(main_args[1:])

        if args.task not in tasks:
            print(("task must be one of {}. was {}".format(", ".join(list(tasks.keys())), args.task)))
            sys.exit(1)

        settings = {
            "env": args.environment,
            "threads": args.threads or 8,
            "requests_per_second": args.requests_per_second or 10,
            "verbose": args.verbose
        }

        return tasks[args.task](settings)

    task = parse_arguments()
    task.start()
    sys.exit(0)


if __name__ == "__main__":
    main(sys.argv[1:])
