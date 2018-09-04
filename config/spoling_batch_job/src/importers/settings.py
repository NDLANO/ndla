import sys
import logging
import watchtower
from StringIO import StringIO
from os import environ
import datetime
import boto3

timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")

env = environ.get("NDLA_ENVIRONMENT", "local")
migration_host = environ.get("MIGRATION_HOST", "localhost:8480")
migration_user = environ.get("MIGRATION_USER", "knowit-migration")
migration_password = environ.get("MIGRATION_PASSWORD", "***REMOVED***")

auth_client_id = environ.get("CLIENT_ID", "***REMOVED***")
auth_client_secret = environ.get("CLIENT_SECRET", "***REMOVED***")

intern_image_api_host = "image-api.ndla-local" if env != "local" else "localhost:30001"
intern_article_api_host = "article-api.ndla-local" if env != "local" else "localhost:30002"
intern_article_import_host = "article-import.ndla-local" if env != "local" else "localhost:30023"
intern_learningpath_api_host = "learningpath-api.ndla-local" if env != "local" else "localhost:30008"

s3_result_bucket_name = environ.get("S3_RESULT_BUCKET_NAME", "{env}-spoling.ndla".format(env=env))
job_name = environ.get("JOB_NAME", "{}-spoling-{}".format(env, timestamp))

def ___setup_logging():
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    if env != "local":
        stream_name = "spoling-{}".format(timestamp)
        boto_session = boto3.session.Session(region_name="eu-central-1")
        logger.addHandler(watchtower.CloudWatchLogHandler(log_group="batch-job-spoling", stream_name=stream_name, boto3_session=boto_session))
    return logger

logger = ___setup_logging()
