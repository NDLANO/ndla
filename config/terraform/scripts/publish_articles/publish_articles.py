from os import environ
from SlackClient import SlackClient
from DraftApiClient import DraftApiClient

draft_client = DraftApiClient(environ["NDLA_CLIENT_ID"], environ["NDLA_CLIENT_SECRET"], environ.get("NDLA_AUTH_AUDIENCE", "ndla_system"))
env = environ.get("NDLA_ENVIRONMENT", "unknown??")

ndla_frontend_host = "ndla.no" if env == "prod" else "www.{}.api.ndla.no".format(env)

def format_publish_error_message(messages):
    if not messages:
        return None
    return """
ERROR - failed to publish {count} articles in environment {env}
-----------------------------------
{messages}
""".format(count=len(messages), env=env, messages=messages)

def format_publish_status(statuses):
    published = ["https://{host}/article/{id}".format(host=ndla_frontend_host, id=article["id"]) for article in statuses]
    if not published:
        return None
    return """
Published {pub_count} articles in environment {env}
-----------------------
{pub_messages}
""".format(pub_count=len(published), env=env, pub_messages="\n".join(published))

def publish_articles():
    succeeded, failed = draft_client.change_status_on_articles("QUEUED_FOR_PUBLISHING", "PUBLISHED")
    return format_publish_status(succeeded), format_publish_error_message(failed)

def format_unpublish_error_message(messages):
    if not messages:
        return None
    return """
ERROR - failed to unpublish {count} articles in environment {env}
-----------------------------------
{messages}
""".format(count=len(messages), env=env, messages=messages)

def format_unpublish_status(statuses):
    unpublished = ["https://{host}/article/{id}".format(host=ndla_frontend_host, id=article["id"]) for article in statuses]
    if not unpublished:
        return None
    return """
Unpublished {unpub_count} articles in environment {env}
-----------------------
{unpub_messages}
""".format(unpub_count=len(unpublished), env=env, unpub_messages="\n".join(unpublished))

def unpublish_articles():
    succeeded, failed = draft_client.change_status_on_articles("AWAITING_UNPUBLISHING", "UNPUBLISHED")
    return format_unpublish_status(succeeded), format_unpublish_error_message(failed)

def main():
    publish_success, publish_error = publish_articles()
    unpublish_success, unpublish_error = unpublish_articles()

    print("Published sucessfully: {}".format(publish_success))
    print("Published failed: {}".format(publish_error))
    print("Unpublished sucessfully: {}".format(unpublish_success))
    print("Unpublished failed: {}".format(unpublish_error))

    knowit_client = SlackClient(environ["KNOWIT_SLACK_TOKEN"], "ndla-publishing")
    knowit_client.send_file("article-publish-status.txt", "Article publish status", publish_success)
    knowit_client.send_file("article-publish-failure.txt", "Failed to publish articles", publish_error)
    knowit_client.send_file("article-unpublish-status.txt", "Article unpublish status", unpublish_success)
    knowit_client.send_file("article-unpublish-failure.txt", "Failed to unpublish articles", unpublish_error)

    if env == "prod":
        ndla_client = SlackClient(environ["NDLA_SLACK_TOKEN"], "tekniskutvikling")
        ndla_client.send_file("article-unpublish-failure.txt", "Failed to unpublish articles", unpublish_error)
        ndla_client.send_file("article-publish-failure.txt", "Failed to publish articles", publish_error)

    return 0

def lambda_handler(event, context):
    return main()

if __name__ == "__main__":
    main()

