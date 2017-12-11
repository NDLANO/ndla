import requests
from json import dumps

slack_token = "***REMOVED***"
slack_channel = "ndla-publishing"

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

def draft_api_url(path):
    draft_api_host = "draft-api.ndla-local"
    return "http://{}{}".format(draft_api_host, path)

def publish_articles():
    resp = requests.post(draft_api_url("/articles/publish"))
    if resp.status_code != 200:
        return {
            "code": "error",
            "message": "Failed to publish articles. Response from server was '{}'".format(resp.text)
        }
    return resp.json()

def send_error_message(status):
    content = """
ERROR - failed to publish articles
-----------------------------------
{}
""".format(status["message"])
    return send_slack_file("article-publish-failure.txt", "Failed to publish articles", content)

def send_publish_status(status):
    published = [str(id) for id in status.get("succeeded", [])]
    non_published = ["{} - {}".format(err["id"], err["msg"]) for err in status.get("failed", [])]
    content = """
Published articles
-------------------
{}

Articles failed to publish
--------------------------
{}
""".format("\n".join(published), "\n".join(non_published))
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

