import json
import time
from os import environ
from typing import Any

import requests
from dateutil import parser

ndla_environment = environ.get("NDLA_ENVIRONMENT", "dev")
slack_channel = environ["SLACK_CHANNEL"]
slack_token = environ["SLACK_TOKEN"]
slack_user = f"NDLA Alarm Bot - {ndla_environment}"
slack_url = "https://slack.com/api/chat.postMessage"


def to_timestamp(timestring: str) -> int:
    return int(time.mktime(parser.parse(timestring).timetuple()))


def create_attachment(
    clr: str, timestamp: int, title: str, text: str
) -> dict[str, Any]:
    return {"title": title, "color": clr, "ts": timestamp, "text": text}


def send_slack(icon_emoji: str, attachment: dict[str, Any]) -> None:
    """
    Receive attachment and send message to the correct Slack channel

    :param attachment:
    A Python dictionary containing title, color, timestamp and text
    """

    payload_attachment = json.dumps([attachment])
    payload = {
        "token": slack_token,
        "channel": slack_channel,
        "username": slack_user,
        "attachments": payload_attachment,
        "icon_emoji": icon_emoji,
    }

    requests.post(slack_url, data=payload)


def parse_event(event: dict[str, Any]) -> dict[str, Any] | None:
    sns_event = event["Sns"]
    event_json = json.loads(sns_event["Message"])
    new_state = event_json["NewStateValue"]
    old_state = event_json["OldStateValue"]

    # We only care about the event if there is a change in state
    if new_state == old_state:
        return None

    metric = json.loads(sns_event["Message"])["AlarmName"]
    summary = f"The alarm has changed from {old_state} to {new_state}"
    reason = json.loads(sns_event["Message"])["NewStateReason"]

    timestamp = to_timestamp(sns_event["Timestamp"])
    title = f"{metric} - {summary}"
    if new_state == "OK":
        message = f"{new_state}\n{reason}"
        color = "#008800"
    else:
        message = f"{new_state}\n{reason}"
        color = "#ff0000"

    return create_attachment(color, timestamp, title, message)


def lambda_handler(events: dict[str, Any], context: Any) -> dict[str, Any]:
    for event in events["Records"]:
        attachment = parse_event(event)
        if attachment:
            send_slack(":abbor:", attachment)

    return events
