#!/usr/bin/python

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

def to_timestamp(timestring):
    return int(time.mktime(parser.parse(timestring).timetuple()))

def create_message(msg):
    color = {
        "green": "#66e066",
        "red": "#e06666",
        "gray": "#cccccc"
    }
    color_map = {
        "autoscaling:EC2_INSTANCE_LAUNCH" : color["gray"],
        "autoscaling:EC2_INSTANCE_LAUNCH_ERROR": color["red"],
        "autoscaling:EC2_INSTANCE_TERMINATE": color["gray"],
        "autoscaling:EC2_INSTANCE_TERMINATE_ERROR": color["red"]
    }

    event = msg["Event"]
    title = msg["AutoScalingGroupName"]
    text = "%s. %s" % (msg["Description"], msg["Cause"])
    return Attachment(color_map[event], to_timestamp(msg["Time"]), title, text)

def send_slack(message):
    """
    Send Slack Message to Deployments Channel
    """
    payload = {
        "token": slack_token,
        "channel": slack_channel,
        "username": slack_user,
        "attachments": json.dumps([create_message(message)])
    }
    query_string = urllib.urlencode(payload)
    url = slack_url + '?' + query_string
    response = urllib2.urlopen(slack_url, data=query_string).read()

def lambda_handler(event, context):
    message = event["Records"][0]["Sns"]["Message"]
    send_slack(json.loads(message))
    return message

# The commented out code below is used for testing/developement of the lambda function
#
# if __name__ == "__main__":
#    a = {
#        u'Records': [
#            {
#                u'EventSource': u'aws:sns',
#                u'EventSubscriptionArn': u'arn:aws:sns:eu-central-1:910073758480:autoscalingNotifications:01a1ef5a-df79-481e-8fca-2ed71cf0dde0',
#                u'EventVersion': u'1.0',
#                u'Sns': {
#                    u'Message': u'{"Progress":50,"AccountId":"910073758480","Description":"Terminating EC2 instance: i-0d098db0","RequestId":"0b858b4e-654c-4211-907f-c1c80d3ab5e4","EndTime":"2016-08-08T13:23:00.689Z","AutoScalingGroupARN":"arn:aws:autoscaling:eu-central-1:910073758480:autoScalingGroup:66e5e088-79af-4057-bdb2-621fd0094b18:autoScalingGroupName/kes-oembed-proxy","ActivityId":"0b858b4e-654c-4211-907f-c1c80d3ab5e4","StartTime":"2016-08-08T13:21:06.892Z","Service":"AWS Auto Scaling","Time":"2016-08-08T13:23:00.689Z","EC2InstanceId":"i-0d098db0","StatusCode":"InProgress","StatusMessage":"","Details":{"Subnet ID":"subnet-c15096a9","Availability Zone":"eu-central-1a"},"AutoScalingGroupName":"kes-oembed-proxy","Cause":"At 2016-08-08T13:21:06Z an instance was taken out of service in response to a launch failure.","Event":"autoscaling:EC2_INSTANCE_TERMINATE"}',
#                    u'MessageAttributes': {   },
#                    u'MessageId': u'd57d024c-ddbf-5a6b-934e-526e544b3a4f',
#                    u'Signature': u'L63q4WZmI3tL7UsQEEOxog/mUkvxGrVY026uBJvJZtnCnyqbx5Xf/jvyz2HSaU6s+DAR73llNN8T+kEH3PZp8wb0QzbmwPiCF5/+JBCAJJC1ut2pfNjdhaFVIOHIrndcwRzZTYXfLO9DKOkt4E189GfpbdUz+nYrtrxhz6EQVEzVWOZqql1isant3YeJwU2vIsUjsxUYyX4XDkhekWMF7L/F9YK+FStndhRSu4bWcvljtJ9/3VTigOe60tWYVaxnhYEFKFcGpo5NpbCZ7zDkNRoJbXy68DDaJS+CEgdU7b8c8lq7qjLaC73iTcLUh6LK6jaH3A0rhSDdki2COoRT2Q==',
#                    u'SignatureVersion': u'1',
#                    u'SigningCertUrl': u'https://sns.eu-central-1.amazonaws.com/SimpleNotificationService-bb750dd426d95ee9390147a5624348ee.pem',
#                    u'Subject': u'Auto Scaling: termination for group "kes-oembed-proxy"',
#                    u'Timestamp': u'2016-08-08T13:23:00.738Z',
#                    u'TopicArn': u'arn:aws:sns:eu-central-1:910073758480:autoscalingNotifications',
#                    u'Type': u'Notification',
#                    u'UnsubscribeUrl': u'https://sns.eu-central-1.amazonaws.com/?Action=Unsubscribe&SubscriptionArn=arn:aws:sns:eu-central-1:910073758480:autoscalingNotifications:01a1ef5a-df79-481e-8fca-2ed71cf0dde0'
#                }
#            }
#        ]
#    }
#
#    print json.dumps(a, indent=4)
#    lambda_handler(a, None)
#
# Example Message object
#{
#    "StatusCode": "InProgress",
#    "AutoScalingGroupARN": "arn:aws:autoscaling:eu-central-1:910073758480:autoScalingGroup:66e5e088-79af-4057-bdb2-621fd0094b18:autoScalingGroupName/kes-oembed-proxy",
#    "Description": "Terminating EC2 instance: i-0d098db0",
#    "Service": "AWS Auto Scaling",
#    "Details": {
#        "Availability Zone": "eu-central-1a",
#        "Subnet ID": "subnet-c15096a9"
#    },
#    "AutoScalingGroupName": "kes-oembed-proxy",
#    "ActivityId": "0b858b4e-654c-4211-907f-c1c80d3ab5e4",
#    "EC2InstanceId": "i-0d098db0",
#    "RequestId": "0b858b4e-654c-4211-907f-c1c80d3ab5e4",
#    "StartTime": "2016-08-08T13:21:06.892Z",
#    "Time": "2016-08-08T13:23:00.689Z",
#    "Progress": 50,
#    "EndTime": "2016-08-08T13:23:00.689Z",
#    "Cause": "At 2016-08-08T13:21:06Z an instance was taken out of service in response to a launch failure.",
#    "Event": "autoscaling:EC2_INSTANCE_TERMINATE",
#    "StatusMessage": "",
#    "AccountId": "910073758480"
#}
#
