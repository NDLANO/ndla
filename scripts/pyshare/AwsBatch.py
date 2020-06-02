
import boto3
import shlex

from .ApiClients import MigrationApiClient
from .ndla_boto3 import AWSClient
from .ndla_settings import aws_accounts, import_client_creds


def get_fetchandrun_environment_dictionary(env, batch_s3_url, job_name, s3_result_bucket):
    migration_user, migration_pass = MigrationApiClient.get_migration_api_credentials()
    import_client_id, import_client_secret = import_client_creds(env)
    return [
        {
            "name": "NDLA_ENVIRONMENT",
            "value": env,
        },
        {
            "name": "BATCH_FILE_S3_URL",
            "value": batch_s3_url,
        },
        {
            "name": "BATCH_FILE_TYPE",
            "value": "zip"
        },
        {
            "name": "MIGRATION_HOST",
            "value": "knowitapi.ndla.no"
        },
        {
            "name": "MIGRATION_USER",
            "value": migration_user
        },
        {
            "name": "MIGRATION_PASSWORD",
            "value": migration_pass
        },
        {
            "name": "CLIENT_ID",
            "value": import_client_id
        },
        {
            "name": "CLIENT_SECRET",
            "value": import_client_secret
        },
        {
            "name": "JOB_NAME",
            "value": job_name
        },
        {
            "name": "S3_RESULT_BUCKET_NAME",
            "value": s3_result_bucket
        },
        {
            "name": "GIT_PYTHON_REFRESH",
            "value": "quiet"
        },
        {
            "name": "AWS_DEFAULT_REGION",
            "value": "eu-central-1"
        }

    ]


class AwsBatch:
    def __init__(self, env):
        with AWSClient(env) as client:
            self.env = env
            self.client = boto3.client("batch", **client.aws_credentials)

    def list_job_definitions(self):
        with AWSClient(self.env):
            return self.client.describe_job_definitions()

    def start_job(self, job_name, definition_name, queue_name):
        return self.client.submit_job(jobName=job_name, jobDefinition=definition_name, jobQueue=queue_name)

    def new_fetch_and_run_job_definition(self, definition_name, batch_s3_url, job_name, s3_result_bucket, command):
        container_properties = {
            "image": f"{aws_accounts['prod']}.dkr.ecr.eu-central-1.amazonaws.com/ndla/fetch_and_run",
            "vcpus": 1,
            "memory": 512,
            "command": shlex.split(command),
            "environment": get_fetchandrun_environment_dictionary(self.env, batch_s3_url, job_name, s3_result_bucket)
        }

        return self.client.register_job_definition(jobDefinitionName=definition_name, type="container",
                                                   containerProperties=container_properties)
