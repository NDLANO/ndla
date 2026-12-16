from __future__ import annotations

import json
import time
from dataclasses import dataclass
from time import struct_time
from typing import TypedDict

import requests

from .. import ndla_settings as settings
from ..ApiClients.grafana import GrafanaApiClient
from ..componentinfo import ComponentInfo
from ..docker_tags import short_tag
from ..exceptions import NdlaError
from ..ndla_boto3 import AWSClient

SLACK_ENDPOINT = "https://slack.com/api/chat.postMessage"


class AttachmentDict(TypedDict):
    title: str
    title_link: str
    color: str
    ts: struct_time
    text: str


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
        f"Ny versjon av {component_info.component_name} med commit {short_tag(tag)} er lagt ut "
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
        raise NdlaError(
            f"Failed to publish results to slack: response ({resp.status_code}) "
            f"body was '{resp.text}'"
        )


def send_ndla_slack_message_hook(
    component_info: ComponentInfo, _deploy_info: DeploymentInfo
) -> None:
    if component_info.is_production_env():
        send_ndla_slack_message(component_info)


@dataclass
class DeploymentInfo:
    name: str
    old_image: str
    new_image: str


def post_grafana_annotation(
    component_info: ComponentInfo, deploy_info: DeploymentInfo
) -> None:
    """Post an annotation to Grafana about a successful production deployment."""

    env = component_info.environment
    grafana = GrafanaApiClient(env=env)
    annotation_string = (
        f"Deployed: '{deploy_info.name}:{deploy_info.new_image}'.\n"
        f"Upgraded from previous version '{deploy_info.name}:{deploy_info.old_image}'"
    )
    grafana.post_annotation(annotation_string, ["deploy"])
