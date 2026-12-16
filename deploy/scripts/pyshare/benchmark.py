#!/usr/bin/env python

import sys
from argparse import ArgumentParser
from typing import Any, ClassVar

from .benchmarks import ArticleSearch, ImageScaling, Locust
from .command import Command


class Benchmark(Command):
    tasks: ClassVar[dict[str, Any]] = {
        "imagescaling": ImageScaling,
        "articlesearch": ArticleSearch,
        "locust": Locust,
    }

    def start(self) -> None:
        if self.args.task not in self.tasks:
            print(
                "task must be one of {}. was {}".format(
                    ", ".join(list(self.tasks.keys())), self.args.task
                )
            )
            sys.exit(1)

        settings = {
            "env": self.args.environment,
            "threads": self.args.threads or 8,
            "requests_per_second": self.args.requests_per_second or 10,
            "verbose": self.args.verbose,
        }

        class_ = self.tasks[self.args.task]
        task: ImageScaling | ArticleSearch | Locust = class_(settings)  # type: ignore
        task.start()

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = "Benchmark ndla services"
        parser.add_argument(
            "task",
            help="The task to perform ({})".format(
                " or ".join(list(Benchmark.tasks.keys()))
            ),
        )
        parser.add_argument("environment", help="The target environment")
        parser.add_argument(
            "-v", "--verbose", action="store_true", help="More verbose logging"
        )

        group = parser.add_mutually_exclusive_group()
        group.add_argument(
            "-t", "--threads", type=int, help="The number of threads to use"
        )
        group.add_argument(
            "-r",
            "--requests-per-second",
            type=int,
            help="""The number of requests to send per second.
                                                                            This can be overridden with specifying a
                                                                            file called 'rps' with only an integer in
                                                                            the same folder as the command is executed.
                                                                            """,
        )

    @staticmethod
    def help() -> str:
        return "Benchmarking commands"
