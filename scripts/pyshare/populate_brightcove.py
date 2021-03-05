import json
import re
import boto3

from .ApiClients import BrightcoveApiClient
from .ndla_utils import warning_message, info_message

s3_client = boto3.client('s3')
brightcove_client = BrightcoveApiClient()
languages = {'nb-NO': 'Bokmål', 'nn-NO': 'Nynorsk', 'de-DE': 'Deutsch', 'EN': 'English'}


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
                keys.append(k)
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
        print(resp.status_code)
        warning_message(f'Could not patch video with ID {video_id}. Failed with response: \n {resp.text}')


def _create_and_patch_text_tracks(paths):
    """
    :param paths: list of paths sorted by ids and language prioritized by global list languages
    """
    text_tracks = []
    current_id = ''
    for path in paths:
        s3_directory, video_id, srclang, file_ending = re.split('[/|.]', path)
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


def main():
    paths = _get_video_text_paths('videotekster', 'statisk.ndla.no')
    paths.sort(key=lambda i: (i, languages[i.split('.')[1]]))
    _create_and_patch_text_tracks(paths)


if __name__ == "__main__":
    main()
