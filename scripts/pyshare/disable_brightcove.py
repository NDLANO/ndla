import argparse
import json

from .command import Command
from .ApiClients import BrightcoveApiClient
from .ndla_utils import warning_message, info_message


def _patch_brightcove(video_id: str) -> None:
    """
    :param video_id: for brightcove video to disable
    """
    json_body = json.dumps({"state": "INACTIVE"})
    brightcove_client = BrightcoveApiClient()
    resp = brightcove_client.patch_video_with_body(video_id, json_body)
    if resp.ok:
        info_message(f"Video with ID {video_id} was successfully disabled")
    else:
        warning_message(
            f"Could not patch video with ID {video_id}. Failed with response: \n {resp.text}"
        )


class DisableBrightcove(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.dry_run: bool = self.args.dry_run

    def start(self) -> None:
        with open(self.args.file) as f:
            video_ids = f.read().splitlines()
            for video_id in video_ids:
                if self.dry_run:
                    info_message(f"Would disable video with id: {video_id}")
                else:
                    _patch_brightcove(video_id)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Disable brightcove videos"
        parser.epilog = """Example:
        $ {prog} <path> # Reads file from local directory and disables brightcove videos with the ids in the file
            """
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument(
            "file",
            help="File with brightcove video ids to disable. One id per line.",
            nargs="?",
        )
        parser.add_argument(
            "--dry-run",
            "-d",
            help="Dry run. Do not actually disable videos, just print info to terminal.",
            action="store_true",
        )

    @staticmethod
    def help() -> str:
        return "Disables brightcove videos"
