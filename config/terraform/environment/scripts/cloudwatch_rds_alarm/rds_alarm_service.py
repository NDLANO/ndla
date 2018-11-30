from __future__ import print_function

from os import environ
import json
import requests
import time
from dateutil import parser

slack_channel = "ndla-monitoring"
slack_token = environ["SLACK_TOKEN"]
ndla_client_id = environ["NDLA_CLIENT_ID"]
ndla_client_secret = environ["NDLA_CLIENT_SECRET"]
ndla_auth_audience = environ.get("NDLA_AUTH_AUDIENCE", "ndla_system")
slack_user = 'RDS Alarm Bot'
slack_url = 'https://slack.com/api/chat.postMessage'

def to_timestamp(timestring):
    return int(time.mktime(parser.parse(timestring).timetuple()))

def create_attachment(clr, timestamp, title, text):
    return {
        "title": title,
        "color": clr,
        "ts": timestamp,
        "text": text
    }


def send_slack(icon_emoji, attachment):
    """
    Receive attachment and send message to the correct Slack channel

    :param attachment:
    A Python dictionary containing title, color, timestamp and text
    """

    payload_attachment = json.dumps([attachment])
    payload = {
        'token': slack_token,
        'channel': slack_channel,
        'username': slack_user,
        'attachments': payload_attachment,
        'icon_emoji': icon_emoji,
    }

    requests.post(slack_url, data=payload)

def parse_event(event):
    event_message = json.loads(event["Message"])
    new_state = event_message.get("NewStateValue")
    old_state = event_message.get("OldStateValue")

    # We only care about the event if there is a change in state
    if new_state == old_state:
        return None, None

    trigger = event_message.get("Trigger", {})
    dimensions = trigger.get("Dimensions", [])
    dimensions = ", ".join(map(lambda d: d["name"] + ": " + d["value"], dimensions))
    subject = event.get("Subject", dimensions)

    description = event_message.get("AlarmDescription")
    metric = trigger.get("MetricName")
    new_state_reason = event_message.get("NewStateReason")

    timestamp = to_timestamp(event_message.get("StateChangeTime"))
    title = "{metric} - {subject}".format(metric=metric, subject=subject)
    if new_state == "OK":
        message = "{dimensions}\n{reason}".format(dimensions=dimensions, reason=new_state_reason)
        color = "#00ff00"
        icon_emoji = ":woohoo:"
    else:
        message = "{dimensions}\n{description}\n{reason}".format(dimensions=dimensions, description=description, reason=new_state_reason)
        color = "#ff0000"
        icon_emoji = ":no:"

    return icon_emoji, create_attachment(color, timestamp, title, message)

def lambda_handler(events, context):
    for event in events.get("Records", []):
        icon_emoji, attachment = parse_event(event.get("Sns"))
        if attachment:
            send_slack(icon_emoji, attachment)

    return events