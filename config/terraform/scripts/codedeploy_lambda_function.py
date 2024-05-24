#!/usr/bin/python

from dateutil import parser
from settings import *
import json
import time
import re
import urllib
import urllib2
import boto3


def to_timestamp(time_string):
    return int(time.mktime(parser.parse(time_string).timetuple()))


def get_deployment_info(deployment_id):
    cli = boto3.client("codedeploy")
    return cli.get_deployment(deploymentId=deployment_id)["deploymentInfo"]


def get_release_info(s3_bucket, s3_key):
    client = boto3.client("s3")
    return client.head_object(Bucket=s3_bucket, Key=s3_key)


def list_releases(s3_bucket, component):
    def s3_objects_sort_by_date(lst, newest_first=True):
        return sorted(
            lst.get("Contents", []),
            key=lambda x: time.mktime(x["LastModified"].timetuple()),
            reverse=newest_first,
        )

    client = boto3.client("s3")
    return s3_objects_sort_by_date(
        client.list_objects_v2(Bucket=s3_bucket, Prefix=component)
    )


def is_latest(bucket, component, release_id):
    releases = list_releases(bucket, component)
    latest = releases[0]
    return latest["Key"].endswith(release_id + ".zip")


def generate_aws_url(region, deployment_id):
    return "https://{}.console.aws.amazon.com/codedeploy/home?region={}#/deployments/{}".format(
        region, region, deployment_id
    )


def build_slack_attachment(json_message):
    """
    Build an attachment dictionary for the Slack message

    :param json_message:
    A JSON based Python dictionary

    :return attachment:
    A Python dictionary containing title, color, timestamp and text
    """

    def create_attachment(clr, timestamp, title, text, link):
        return {
            "title": title,
            "title_link": link,
            "color": clr,
            "ts": timestamp,
            "text": text,
        }

    def get_status_message():
        keys = ["Succeeded", "Failed", "Skipped", "InProgress", "Pending"]
        overview_numbers = tuple(json_message["deploymentOverview"][x] for x in keys)
        status_msg = ", ".join(map(lambda x: x + ": %d", keys)) % overview_numbers
        # Return status message, and a flag indicating if the deploy fully succeeded or not
        return status_msg, 0 == sum(overview_numbers[1:])

    status = json_message["status"]
    deployment_info = get_deployment_info(json_message["deploymentId"])
    release_info = deployment_info["revision"]["s3Location"]

    release_bucket, release_key = release_info["bucket"], release_info["key"]
    release_key_regex = re.search(r"^(.*)/(.*).zip$", release_info["key"])
    component, release = release_key_regex.groups()

    release_object_meta = get_release_info(release_bucket, release_key)

    creator = deployment_info["creator"]
    creator_username = (
        deployment_info.get("description") if creator.lower() != "autoscaling" else ""
    )

    username = " " + creator_username if creator_username else ""
    release_date = release_object_meta["LastModified"].strftime("%c")
    latest = " (latest)" if is_latest(release_bucket, component, release) else ""

    aws_url = generate_aws_url(json_message["region"], json_message["deploymentId"])

    # Create attachment based on status type
    if status == "CREATED":
        description = "{creator}{username} started deploying {release}{latest} released on {date}".format(
            creator=creator.title(),
            username=username,
            release=release,
            latest=latest,
            date=release_date,
        )

        attachment = create_attachment(
            "#cccccc",
            to_timestamp(json_message["createTime"]),
            json_message["applicationName"],
            description,
            aws_url,
        )
    elif status == "SUCCEEDED":
        description = "Deployment of {release} initiated by {creator}{username} succeeded:\n".format(
            release=release, creator=creator, username=username
        )
        status_message, fully_succeeded = get_status_message()
        color = "#66e066" if fully_succeeded else "#fff200"
        attachment = create_attachment(
            color,
            to_timestamp(json_message["completeTime"]),
            json_message["applicationName"],
            description + status_message,
            aws_url,
        )
    else:
        # Assume 'FAILED'
        description = (
            "Deployment of {release} initiated by {creator}{username} failed\n".format(
                release=release, creator=creator, username=username
            )
        )
        status_message, _ = get_status_message()
        error = json_message["errorInformation"]
        status_message += "\n%s: %s" % (error["ErrorCode"], error["ErrorMessage"])
        attachment = create_attachment(
            "#e06666",
            to_timestamp(json_message["completeTime"]),
            json_message["applicationName"],
            description + status_message,
            aws_url,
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

    if "deploymentOverview" in json_message:
        json_message["deploymentOverview"] = json.loads(
            json_message["deploymentOverview"]
        )

    if "errorInformation" in json_message:
        json_message["errorInformation"] = json.loads(json_message["errorInformation"])

    return json_message


def send_slack(attachment):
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
