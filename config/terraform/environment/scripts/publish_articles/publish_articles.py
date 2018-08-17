import requests
from json import dumps
from os import environ

slack_channel = "ndla-publishing"
slack_token = environ["SLACK_TOKEN"]
ndla_client_id = environ["NDLA_CLIENT_ID"]
ndla_client_secret = environ["NDLA_CLIENT_SECRET"]
ndla_auth_audience = environ.get("NDLA_AUTH_AUDIENCE", "ndla_system")
ndla_env = environ.get("NDLA_ENVIRONMENT", "unknown??")

def send_slack_file(filename, title, content):
    data = {
        "token": slack_token,
        "channels": slack_channel,
        "filename": filename,
        "filetype": "txt",
        "title": title,
        "content": content,
    }
    resp = requests.post("https://slack.com/api/files.upload", data=data)
    if resp.status_code != 200:
        raise Exception("Failed to publish results to slack: response ({}) body was '{}'".format(resp.status_code, resp.text))
    return resp.json()

def get_ndla_access_token():
    token_response = requests.post("https://ndla.eu.auth0.com/oauth/token", json={"grant_type": "client_credentials",
                                                                                  "client_id": ndla_client_id,
                                                                                  "client_secret": ndla_client_secret,
                                                                                  "audience": ndla_auth_audience})
    if not token_response.status_code == 200:
        raise Exception("Error retrieving authentication token. Received status {} and response {}".format(token_response.status_code, token_response.json()))
    return token_response.json()["access_token"]

def publish_articles():
    access_token = get_ndla_access_token()
    resp = requests.post("http://draft-api.ndla-local/intern/articles/publish/", headers={"Authorization": "Bearer {}".format(access_token)})
    if resp.status_code != 200:
        return {
            "code": "error",
            "message": "Failed to publish articles ({}). Response from server was '{}'".format(resp.status_code, resp.text)
        }
    return resp.json()

def send_error_message(status):
    content = """
ERROR - failed to publish articles in environment {env}
-----------------------------------
{messages}
""".format(env=ndla_env, messages=status["message"])
    return send_slack_file("article-publish-failure.txt", "Failed to publish articles", content)

def send_publish_status(status):
    published = [str(id) for id in status.get("succeeded", [])]
    non_published = ["{} - {}".format(err["id"], err["message"]) for err in status.get("failed", [])]
    content = """
Published articles ({pub_count}) in environment {env}
-----------------------
{pub_messages}

Articles failed to publish ({fail_count}) in environment {env}
-------------------------------
{fail_messages}
""".format(pub_count=len(published), env=ndla_env, pub_messages="\n".join(published), fail_count=len(non_published), fail_messages="\n".join(non_published))
    return send_slack_file("article-publish-status.txt", "Article publish status", content)

def main():
    status = publish_articles()
    print dumps(status, indent=2)

    if "code" in status and status["code"] == "error":
        return send_error_message(status)
    else:
        return send_publish_status(status)

def lambda_handler(event, context):
    return main()

