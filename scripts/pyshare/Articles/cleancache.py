import os
import sys
from argparse import Namespace, ArgumentParser

from termcolor import colored

from ..ndla_utils import info_message, confirm
from ..ndla_settings import ndla_deploy_path
from .QuerysearchSubCommand import QuerysearchSubCommand


class CleanCache(QuerysearchSubCommand):
    def __init__(self, args: Namespace):
        super().__init__(args)

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument(
            "--force", "-f", help="Dont ask before deleting cached files"
        )

    @staticmethod
    def help() -> str:
        return "Clean cached querysearch article dumps"

    def start(self) -> None:
        tmp_dir = os.path.join(ndla_deploy_path, ".tmp")
        files_to_delete = [
            os.path.join(tmp_dir, x)
            for x in os.listdir(tmp_dir)
            if x.startswith("dump_cache_")
        ]
        if len(files_to_delete) < 1:
            info_message(f"No cached files found in cache at {tmp_dir}")
            sys.exit(0)

        info_message("Deleting files:")
        for file in files_to_delete:
            print(colored(f"> {file}", "red"))

        if not self.args.force:
            confirm("Would you like to continue?", default=True)

        for file in files_to_delete:
            os.remove(file)
