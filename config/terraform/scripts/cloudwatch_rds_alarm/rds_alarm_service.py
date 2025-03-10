from __future__ import print_function

from os import environ
import json
import requests
import time
from dateutil import parser

slack_channel = "ndla-monitoring" if environ["NDLA_ENVIRONMENT"] == "prod" else "ndla-monitoring-test"
slack_token = environ["SLACK_TOKEN"]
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

def parse_event(event_json):
    sns_event = event_json["Records"][0]["Sns"]
    new_state = json.loads(sns_event['Message'])['NewStateValue']
    old_state = json.loads(sns_event['Message'])['OldStateValue']

    # We only care about the event if there is a change in state
    if new_state == old_state:
        return None, None

    metric = json.loads(sns_event['Message'])['AlarmName']
    summary = f"The alarm has changed from {old_state} to {new_state}"
    reason = json.loads(sns_event['Message'])['NewStateReason']

    timestamp = to_timestamp(sns_event['Timestamp'])
    title = "{metric} - {summary}".format(metric=metric, summary=summary)
    if new_state == "OK":
        message = "{new_state}\n{reason}".format(new_state=new_state, reason=reason)
        color = "#008800"
        icon_emoji = ":woohoo:"
    else:
        message = "{new_state}\n{reason}".format(new_state=new_state, reason=reason)
        color = "#ff0000"
        icon_emoji = ":no:"

    return icon_emoji, create_attachment(color, timestamp, title, message)

def lambda_handler(events, context):
    icon_emoji, attachment = parse_event(events)
    if attachment:
        send_slack(icon_emoji, attachment)

    return events
