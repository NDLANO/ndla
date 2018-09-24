from os import environ
from SlackClient import SlackClient
from DraftApiClient import DraftApiClient

slack_client = SlackClient(environ["SLACK_TOKEN"], "ndla-publishing")
draft_client = DraftApiClient(environ["NDLA_CLIENT_ID"], environ["NDLA_CLIENT_SECRET"], environ.get("NDLA_AUTH_AUDIENCE", "ndla_system"))
env = environ.get("NDLA_ENVIRONMENT", "unknown??")

ndla_frontend_host = "ndla.no" if env == "prod" else "www.{}.api.ndla.no".format(env)

def send_publish_error_message(messages):
    content = """
ERROR - failed to publish {count} articles in environment {env}
-----------------------------------
{messages}
""".format(count=len(messages), env=env, messages=messages)
    return slack_client.send_file("article-publish-failure.txt", "Failed to publish articles", content)

def send_publish_status(statuses):
    published = ["https://{host}/article/{id}".format(host=ndla_frontend_host, id=article["id"]) for article in statuses]
    content = """
Published {pub_count} articles in environment {env}
-----------------------
{pub_messages}
""".format(pub_count=len(published), env=env, pub_messages="\n".join(published))
    return slack_client.send_file("article-publish-status.txt", "Article publish status", content)

def publish_articles():
    succeeded, failed = draft_client.change_status_on_articles("QUEUED_FOR_PUBLISHING", "PUBLISHED")
    if len(succeeded) > 0:
        send_publish_status(succeeded)
    if len(failed) > 0:
        send_publish_error_message(failed)


def send_unpublish_error_message(messages):
    content = """
ERROR - failed to unpublish {count} articles in environment {env}
-----------------------------------
{messages}
""".format(count=len(messages), env=env, messages=messages)
    return slack_client.send_file("article-unpublish-failure.txt", "Failed to unpublish articles", content)

def send_unpublish_status(statuses):
    unpublished = ["https://{host}/article/{id}".format(host=ndla_frontend_host, id=article["id"]) for article in statuses]
    content = """
Unpublished {unpub_count} articles in environment {env}
-----------------------
{unpub_messages}
""".format(unpub_count=len(unpublished), env=env, unpub_messages="\n".join(unpublished))
    return slack_client.send_file("article-publish-status.txt", "Article publish status", content)

def unpublish_articles():
    succeeded, failed = draft_client.change_status_on_articles("AWAITING_UNPUBLISHING", "UNPUBLISHED")
    if len(succeeded) > 0:
        send_unpublish_status(succeeded)
    if len(failed) > 0:
        send_unpublish_error_message(failed)

def main():
    publish_articles()
    unpublish_articles()

    return 0

def lambda_handler(event, context):
    return main()

if __name__ == "__main__":
    main()

