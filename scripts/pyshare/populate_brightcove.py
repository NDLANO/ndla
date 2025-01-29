import argparse
import json
import os
import re
import sys
from typing import Any

from botocore.exceptions import ClientError

from .command import Command
from .ndla_boto3 import AWSClient
from .ApiClients import BrightcoveApiClient
from .ndla_settings import static_s3_bucket, production_environment
from .ndla_utils import warning_message, info_message, error_message
from .s3 import S3

videotext_prefix = "videotekster"
languages = {
    "nb-NO": "Bokmål",
    "no-NO": "Bokmål",
    "nn-NO": "Nynorsk",
    "sma": "Sørsamisk",
    "se": "Nordsamisk",
    "de": "Deutsch",
    "de-DE": "Deutsch",
    "en-GB": "English",
    "en": "English",
    "uk": "Ukrainian",
    "es": "Español",
}


def _upload_file_to_s3_bucket(s3: S3, directory: str, file_name: str) -> bool:
    """
    :param s3: s3 client
    :param directory: path to directory containing the file
    :param file_name: file to upload
    :returns: True if file was uploaded, else False
    """
    file_path = f"{directory}/{file_name}"
    object_name = f"{videotext_prefix}/{file_name}"
    try:
        s3.upload_file(file_path, object_name)
    except ClientError as e:
        warning_message(
            f"Could not upload file {file_name}. Failed with ClientError: \n {e.response}"
        )
        return False
    info_message(
        f"File {file_name} was successfully uploaded to {static_s3_bucket()}/{videotext_prefix}"
    )
    return True


def _all_registered_files_for_video(s3: S3, file_name: str) -> list[str]:
    """
    :param s3: s3 client
    :param file_name: file to filter bucket with
    :return: names of all registered files for same video
    """
    registered_files = []
    try:
        video_id, _, _ = re.split("[/.|_]", file_name)
        files = s3.list_objects(f"{videotext_prefix}/{video_id}")
        for file in files:
            registered_files.append(file.get("Key"))
    except ClientError:
        # Defaults to provided file
        registered_files.append(f"{videotext_prefix}/{file_name}")
    return registered_files


def _get_and_upload_files_from_dir(s3: S3, path: str) -> list[str]:
    """
    :param s3: s3 client
    :param path: path to directory containing the text files
    :return: names of files successfully uploaded
    """
    uploaded_files = []
    try:
        with os.scandir(path) as text_files:
            for entry in text_files:
                if entry.name.endswith(".vtt"):
                    if _upload_file_to_s3_bucket(s3, path, entry.name):
                        uploaded_files.extend(
                            _all_registered_files_for_video(s3, entry.name)
                        )
                else:
                    warning_message(
                        f"Did not upload file {entry.name}. Incorrect file ending."
                    )
    except FileNotFoundError as e:
        error_message(e)
        sys.exit(1)
    return list(set(uploaded_files))


def _patch_brightcove(video_id: str, text_tracks: list[Any]) -> None:
    """
    :param video_id: for brightcove video
    :param text_tracks: list of text tracks
    """
    json_body = json.dumps({"text_tracks": text_tracks})
    brightcove_client = BrightcoveApiClient()
    resp = brightcove_client.patch_video_with_body(video_id, json_body)
    if resp.ok:
        info_message(f"Video with ID {video_id} was successfully patched with text")
    else:
        warning_message(
            f"Could not patch video with ID {video_id}. Failed with response: \n {resp.text}"
        )


def _create_and_patch_text_tracks(files: list[str]) -> None:
    """
    :param files: list of video text files sorted by ids and language prioritized by global list languages
    """
    text_tracks: list[Any] = []
    current_id = ""
    for file in files:
        prefix, video_id, srclang, file_ending = re.split("[/.|_]", file)
        if current_id != video_id:
            if current_id != "":
                _patch_brightcove(current_id, text_tracks)
                text_tracks = []
            current_id = video_id
        default = True if text_tracks == [] else False
        text_tracks.append(
            {
                "src": f"https://{static_s3_bucket()}/{file}",
                "srclang": srclang,
                "label": languages[srclang],
                "kind": "captions",
                "mime_type": "text/vtt",
                "status": "published",
                "default": default,
            }
        )
    _patch_brightcove(current_id, text_tracks)


class PopulateBrightcove(Command):
    def start(self) -> None:
        with AWSClient(production_environment) as awsclient:
            environment_credentials = awsclient.get_credentials()
            with S3(
                static_s3_bucket(), production_environment, environment_credentials
            ) as s3:
                if self.args.path is None:
                    all_videotexts = s3.list_objects(videotext_prefix)
                    # The directory videotekster/ is included when listing objects
                    file_names = [
                        d["Key"]
                        for d in all_videotexts
                        if d["Key"] != f"{videotext_prefix}/"
                    ]
                else:
                    file_names = _get_and_upload_files_from_dir(s3, self.args.path)

                file_names.sort(key=lambda i: (i, languages[i.split(".")[1]]))
                _create_and_patch_text_tracks(file_names)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Update brightcove videos with text files"
        parser.epilog = """Example:
        $ {prog} <path> # Uploads text files from local directory to {bucket}/{prefix} and populates the relevant videos
        $ {prog} # Runs through all files at {bucket}/{prefix} and populates the relevant videos
            """.format(
            prog=parser.prog, bucket=static_s3_bucket(), prefix=videotext_prefix
        )
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument(
            "path",
            help="Path to local directory containing video text files",
            nargs="?",
        )

    @staticmethod
    def help() -> str:
        return "Update brightcove videos with text files"
