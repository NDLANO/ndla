from __future__ import annotations

import json
import time
from time import struct_time
from typing import TypedDict

import requests

from .. import ndla_settings as settings
from ..componentinfo import ComponentInfo
from ..ndla_boto3 import AWSClient

SLACK_ENDPOINT = "https://slack.com/api/chat.postMessage"


AttachmentDict = TypedDict(
    "AttachmentDict",
    {
        "title": str,
        "title_link": str,
        "color": str,
        "ts": struct_time,
        "text": str,
    },
)


def send_ndla_slack_message(component_info: ComponentInfo) -> None:
    """Notify NDLA's Slack channel about a successful production deployment."""

    def create_attachment(
        clr: str, timestamp: struct_time, title: str, text: str, link: str
    ) -> AttachmentDict:
        return {
            "title": title,
            "title_link": link,
            "color": clr,
            "ts": timestamp,
            "text": text,
        }

    print("Sending slack message to NDLA")
    aws_username = (
        AWSClient.get_current_user().get("User", {}).get("UserName", "unknown")
    )
    tag = component_info.tag
    if tag == "latest":
        tag = component_info.get_latest_tag()
    repo = (
        "backend"
        if component_info.is_backend_component()
        else component_info.component_name
    )
    github_url = f"https://github.com/NDLANO/{repo}/tree/{tag}"
    description = (
        f"Ny versjon av {component_info.component_name} med commit {tag} er lagt ut "
        f"i {component_info.environment} av {aws_username}\n"
    )
    color = "#66e066"
    attachment = create_attachment(
        color, time.localtime(), component_info.component_name, description, github_url
    )

    payload_attachment = json.dumps([attachment])
    payload = {
        "token": settings.ndla_slack_token,
        "channel": "deploy",
        "username": settings.ndla_slack_username,
        "attachments": payload_attachment,
    }

    # Send message
    resp = requests.post(SLACK_ENDPOINT, data=payload)
    if resp.status_code != 200:
        raise Exception(
            f"Failed to publish results to slack: response ({resp.status_code}) "
            f"body was '{resp.text}'"
        )
