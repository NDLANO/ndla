#!/usr/bin/python

from dateutil import parser
from settings import *
import json
import time
import urllib
import urllib2


def to_timestamp(time_string):
    return int(time.mktime(parser.parse(time_string).timetuple()))


def build_slack_attachment(json_message):
    """
    Build an attachment dictionary for the Slack message

    :param json_message:
    A JSON based Python dictionary

    :return attachment:
    A Python dictionary containing title, color, timestamp and text
    """

    def create_attachment(clr, timestamp, title, text):
        return {
            "title": title,
            "color": clr,
            "ts": timestamp,
            "text": text
        }

    def get_status_message():
        keys = ['Succeeded', 'Failed', 'Skipped', 'InProgress', 'Pending']
        overview_numbers = tuple(json_message['deploymentOverview'][x] for x in keys)
        status_msg = ', '.join(map(lambda x: x + ': %d', keys)) % overview_numbers
        # Return status message, and a flag indicating if the deploy fully succeeded or not
        return status_msg, 0 == sum(overview_numbers[1:])

    status = json_message['status']

    # Create attachment based on status type
    if status == 'CREATED':
        attachment = create_attachment(
            "#cccccc",
            to_timestamp(json_message['createTime']),
            json_message["applicationName"],
            "Deployment started"
        )
    elif status == 'SUCCEEDED':
        status_message, fully_succeeded = get_status_message()
        color = "#66e066" if fully_succeeded else "#fff200"
        attachment = create_attachment(
            color,
            to_timestamp(json_message['completeTime']),
            json_message["applicationName"],
            "Deployment succeeded:\n" + status_message
        )
    else:
        # Assume 'FAILED'
        status_message, _ = get_status_message()
        error = json_message['errorInformation']
        status_message += '\n%s: %s' % (error['ErrorCode'], error['ErrorMessage'])
        attachment = create_attachment(
            "#e06666",
            to_timestamp(json_message['completeTime']),
            json_message["applicationName"],
            "Deployment failed:\n" + status_message
        )

    return attachment


def convert_message_to_json(message):
    """
    :param message:
    JSON formatted string, as described here:
    http://docs.aws.amazon.com/codedeploy/latest/userguide/monitoring-sns-event-notifications-json-format.html

    :return json_message:
    Fully converted Python dictionary
    """

    json_message = json.loads(message)

    if 'deploymentOverview' in json_message:
        json_message['deploymentOverview'] = json.loads(json_message['deploymentOverview'])

    if 'errorInformation' in json_message:
        json_message['errorInformation'] = json.loads(json_message['errorInformation'])

    return json_message


def send_slack(attachment):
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
        'attachments': payload_attachment
    }
    query_string = urllib.urlencode(payload)
    # Send message
    urllib2.urlopen(slack_url, data=query_string).read()


def lambda_handler(event, _):
    """
    This function is called by AWS Lambda

    :param event:
    An event message from AWS

    :param _:
    A context from AWS. This is not used, but must be received.

    :return:
    The deploy message used to construct the Slack message
    """

    message = event["Records"][0]["Sns"]["Message"]
    json_message = convert_message_to_json(message)
    attachment = build_slack_attachment(json_message)
    send_slack(attachment)
    return message
