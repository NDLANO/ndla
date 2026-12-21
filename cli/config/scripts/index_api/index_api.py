import json
import sys
import time
from os import environ
from typing import Any

import requests

slack_channel = "ndla-indexing-errors"
slack_token = environ["SLACK_TOKEN"]
slack_user = "indexbot"
slack_url = "https://slack.com/api/chat.postMessage"
host_variable = environ["API_HOST_VARIABLE"]
hostname = environ[host_variable]
component_name = environ["COMPONENT_NAME"]


def index_search_api() -> dict[str, str]:
    response = requests.post(f"http://{hostname}:80/intern/index")

    if response.status_code not in range(200, 300):
        return {
            "code": "error",
            "message": f"Failed to index {component_name}. Response from server was '{response.text}' with status code {response.status_code}",
        }
    return {"code": "success", "message": response.text}


def create_attachment(
    clr: str, timestamp: float, title: str, text: str
) -> dict[str, Any]:
    return {"title": title, "color": clr, "ts": timestamp, "text": text}


def send_slack(attachment: dict[str, Any]) -> None:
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

    requests.post(slack_url, data=payload)


status = index_search_api()
print(json.dumps(status, indent=2))

if "code" in status and status["code"] == "error":
    attachment = create_attachment(
        "#ff0000",
        time.time(),
        "{} {}".format(component_name, environ.get("NDLA_ENVIRONMENT")),
        status.get("message") or "Something went wrong when indexing...",
    )
    send_slack(attachment)
    sys.exit(1)
sys.exit(0)
