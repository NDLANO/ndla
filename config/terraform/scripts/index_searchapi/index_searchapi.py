from __future__ import print_function

from os import environ
import json
import time
import requests

slack_channel = "ndla-indexing-errors"
slack_token = environ["SLACK_TOKEN"]
slack_user = 'indexbot'
slack_url = 'https://slack.com/api/chat.postMessage'
search_api_host = environ.get('SEARCH_API_HOST', 'search-api.ndla-local')


def index_search_api():
    response = requests.post("http://{}:80/intern/index".format(search_api_host), params={"run-in-background": True})

    if response.status_code not in range(200, 300):
        return {
            "code": "error",
            "message": "Failed to index search-api. Response from server was '{}' with status code {}".format(
                response.text, response.status_code)
        }
    return {"code": "success", "message": response.text}


def create_attachment(clr, timestamp, title, text):
    return {
        "title": title,
        "color": clr,
        "ts": timestamp,
        "text": text
    }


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

    requests.post(slack_url, data=payload)


def lambda_handler(event, context):
    status = index_search_api()
    print(json.dumps(status, indent=2))

    if "code" in status and status["code"] == "error":
        attachment = create_attachment(
            "#ff0000",
            time.time(),
            "search-api {}".format(environ.get("NDLA_ENVIRONMENT")),
            status.get("message") or "Something went wrong when indexing...",
        )
        return send_slack(attachment)

    return status
