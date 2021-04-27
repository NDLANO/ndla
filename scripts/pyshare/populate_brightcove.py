import argparse
import json
import os
import re
import sys
import boto3
from botocore.exceptions import ClientError

from .ApiClients import BrightcoveApiClient
from .ndla_utils import warning_message, info_message, error_message

s3_client = boto3.client('s3')
brightcove_client = BrightcoveApiClient()
languages = {'nb-NO': 'Bokmål', 'nn-NO': 'Nynorsk', 'sma-NO': 'Samisk', 'de-DE': 'Deutsch', 'en': 'English'}


def _upload_file_to_s3_bucket(directory, file_name, prefix, bucket):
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


def _get_and_upload_files_from_dir(path, prefix, bucket):
    """
    :param path: path to directory containing the text files
    :param prefix: pattern to match in s3
    :param bucket: s3 bucket with target contents
    :return: names of files successfully uploaded
    """
    uploaded_files = []
    try:
        with os.scandir(path) as text_files:
            for entry in text_files:
                if entry.name.endswith('.vtt'):
                    if _upload_file_to_s3_bucket(path, entry.name, prefix, bucket):
                        uploaded_files.append(entry.name)
                else:
                    warning_message(f'Did not upload file {entry.name}. Incorrect file ending.')
    except FileNotFoundError as e:
        sys.exit(error_message(e))
    return uploaded_files


def _get_file_names_from_s3_bucket(prefix, bucket, client=s3_client):
    """
    :param prefix: pattern to match in s3
    :param bucket: s3 bucket with target contents
    :param client: initialized s3 client object
    :return: names of files in given prefix in s3 bucket
    """
    files = []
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
                files.append(k.split('/')[1])
            next_token = results.get('NextContinuationToken')
    return files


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


def _create_and_patch_text_tracks(files, prefix, bucket):
    """
    :param files: list of video text files sorted by ids and language prioritized by global list languages
    """
    text_tracks = []
    current_id = ''
    for file in files:
        video_id, srclang, file_ending = re.split('[.]', file)
        if current_id != video_id:
            if current_id != '':
                _patch_brightcove(current_id, text_tracks)
                text_tracks = []
            current_id = video_id
        default = True if text_tracks == [] else False
        text_tracks.append({"src": f'https://{bucket}/{prefix}/{file}',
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
        $ {prog} <path> # Uploads text files from local directory to {bucket}/{prefix} and populates the relevant videos
        $ {prog} # Runs through all files at {bucket}/{prefix} and populates the relevant videos
            """.format(prog=prog, bucket=bucket, prefix=prefix),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument("path", help="Path to local directory containing video text files", nargs="?")
        return parser.parse_args(args)

    args = parse_args(main_args)

    if args.path is None:
        file_names = _get_file_names_from_s3_bucket(prefix, bucket)
    else:
        file_names = _get_and_upload_files_from_dir(args.path, prefix, bucket)

    file_names.sort(key=lambda i: (i, languages[i.split('.')[1]]))
    _create_and_patch_text_tracks(file_names, prefix, bucket)


if __name__ == "__main__":
    main(sys.argv[1:])
