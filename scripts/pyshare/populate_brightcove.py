import argparse
import json
import os
import re
import sys
import boto3
from botocore.exceptions import ClientError

from .ApiClients import BrightcoveApiClient
from .ndla_utils import warning_message, info_message

s3_client = boto3.client('s3')
brightcove_client = BrightcoveApiClient()
languages = {'nb-NO': 'Bokmål', 'nn-NO': 'Nynorsk', 'sma-NO': 'Samisk', 'de-DE': 'Deutsch', 'en': 'English'}


def _upload_file(directory, file_name, prefix, bucket):
    """
    :param directory: path to directory containing the file
    :param file_name: file to upload
    :param prefix: pattern to match in s3
    :param bucket: s3 bucket with target contents
    :returns: True if file was uploaded, else False
    """
    file_path = f'{directory}/{file_name}'
    object_name = f'{prefix}/{file_name}'
    try:
        s3_client.upload_file(file_path, bucket, object_name)
    except ClientError as e:
        warning_message(f'Could not upload file {file_name}. Failed with ClientError: \n {e.response}')
        return False
    info_message(f'File {file_name} was successfully uploaded to {bucket}/{prefix}')
    return True


def _upload_files_from_dir(path, prefix, bucket):
    """
    :param path: path to directory containing the text files
    :param prefix: pattern to match in s3
    :param bucket: s3 bucket with target contents
    :return: paths to files uploaded
    """
    uploaded_files = []
    with os.scandir(path) as text_files:
        for entry in text_files:
            if entry.name.endswith('.vtt'):
                if _upload_file(path, entry.name, prefix, bucket):
                    uploaded_files.append(entry.name)
            else:
                warning_message(f'Did not upload file {entry.name}. Incorrect file ending.')
    return uploaded_files


def _get_video_text_paths(prefix, bucket, client=s3_client):
    """
    :param prefix: pattern to match in s3
    :param bucket: s3 bucket with target contents
    :param client: initialized s3 client object
    :return: paths to files in given prefix in s3 bucket
    """
    keys = []
    next_token = ''
    base_kwargs = {
        'Bucket': bucket,
        'Prefix': prefix,
    }
    while next_token is not None:
        kwargs = base_kwargs.copy()
        if next_token != '':
            kwargs.update({'ContinuationToken': next_token})
        results = client.list_objects_v2(**kwargs)
        contents = results.get('Contents')
        for i in contents:
            k = i.get('Key')
            if k[-1] != '/':
                keys.append(k.split('/')[1])
            next_token = results.get('NextContinuationToken')
    return keys


def _patch_brightcove(video_id, text_tracks):
    """
    :param video_id: for brightcove video
    :param text_tracks: list of text tracks
    """
    # Reset tracks first.
    brightcove_client.patch_video_with_body(video_id, json.dumps({'text_tracks': []}))
    json_body = json.dumps({'text_tracks': text_tracks})
    resp = brightcove_client.patch_video_with_body(video_id, json_body)
    if resp.ok:
        info_message(f'Video with ID {video_id} was successfully patched with text')
    else:
        warning_message(f'Could not patch video with ID {video_id}. Failed with response: \n {resp.text}')


def _create_and_patch_text_tracks(paths):
    """
    :param paths: list of paths sorted by ids and language prioritized by global list languages
    """
    text_tracks = []
    current_id = ''
    for path in paths:
        video_id, srclang, file_ending = re.split('[.]', path)
        if current_id != video_id:
            if current_id != '':
                _patch_brightcove(current_id, text_tracks)
                text_tracks = []
            current_id = video_id
        default = True if text_tracks == [] else False
        text_tracks.append({"src": f'https://statisk.ndla.no/{path}',
                            "srclang": srclang,
                            "label": languages[srclang],
                            "kind": "captions",
                            "mime_type": None,
                            "default": default})
    _patch_brightcove(current_id, text_tracks)


def main(main_args):
    prefix = 'videotekster'
    bucket = 'statisk.ndla.no'

    def parse_args(args):
        prog = "ndla populatebrightcove"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Update brightcove videos with text files",
            epilog="""Example:
        $ {prog} <path> # Uploads text files from local directory to statisk.ndla.no/videotekster and populates the relevant videos
        $ {prog} # Runs through all files at statisk.ndla.no/videotekster and populates the relevant videos
            """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument("path", help="Path to local directory containing video text files", nargs="?")
        return parser.parse_args(args)

    args = parse_args(main_args)

    if args.path is None:
        paths = _get_video_text_paths(prefix, bucket)
    else:
        paths = _upload_files_from_dir(args.path, prefix, bucket)

    paths.sort(key=lambda i: (i, languages[i.split('.')[1]]))
    _create_and_patch_text_tracks(paths)


if __name__ == "__main__":
    main(sys.argv[1:])
