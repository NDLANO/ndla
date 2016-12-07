#!/usr/bin/python

from __future__ import print_function

import json, urllib, urllib2
from dateutil import parser
import time
from settings import *

class Attachment(dict):
    def __init__(self, color, timestamp, title, text):
        self["title"] = title
        self["color"] = color
        self["ts"] = timestamp
        self["text"] = text

def get_deploy_status_message(status):
    keys = ["Succeeded", "Failed", "Skipped", "InProgress", "Pending"]
    overview = json.loads(status["deploymentOverview"])
    deploy_status_message = "Succeeded: %d, Failed: %d, Skipped: %d, InProgress: %d, Pending: %d" %  tuple([overview[x] for x in keys])

    if status["status"] == "FAILED":
        error = json.loads(status["errorInformation"])
        deploy_status_message += "\n%s: %s" % (error["ErrorCode"], error["ErrorMessage"])

    return deploy_status_message

def to_timestamp(timestring):
    return int(time.mktime(parser.parse(timestring).timetuple()))

def build_slack_attachment(status):
    deploy_status = status["status"]
    return {
        "CREATED": lambda s: Attachment("#cccccc", to_timestamp(s["createTime"]), s["applicationName"], "Deployment started"),
        "SUCCEEDED": lambda s: Attachment("#66e066", to_timestamp(s["completeTime"]), s["applicationName"], "Deployment succeeded:\n%s" % (get_deploy_status_message(s))),
        "FAILED": lambda s: Attachment("#e06666", to_timestamp(s["completeTime"]), s["applicationName"], "Deployment failed:\n%s" % (get_deploy_status_message(s)))
    }[deploy_status](status)

def send_slack(message):
    """
    Send Slack Message to Deployments Channel
    """
    payload = {
        "token": slack_token,
        "channel": slack_channel,
        "username": slack_user,
        "attachments": json.dumps([build_slack_attachment(json.loads(message))])
    }
    query_string = urllib.urlencode(payload)
    url = slack_url + '?' + query_string
    response = urllib2.urlopen(slack_url, data=query_string).read()
    
def lambda_handler(event, context):
    message = event['Records'][0]['Sns']['Message']
    send_slack(message)
    return message

