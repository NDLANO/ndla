import io
import json
import time

from .ndla_boto3 import AWSClient
from .ndla_settings import aws_accounts


class ECR(object):
    env_name = None
    bucket_name = None

    def __init__(self, env_name="prod"):
        self.env_name = env_name

    def get_repositories(self):
        AWSClient().login(self.env_name)
        repos = AWSClient().ecr.describe_repositories()
        return repos["repositories"]

    def get_images(self, repo):
        AWSClient().login(self.env_name)
        resp = AWSClient().ecr.describe_images(repositoryName=repo)
        return resp["imageDetails"]

    def create_repository(self, name):
        AWSClient().login(self.env_name)
        return AWSClient().ecr.create_repository(repositoryName=name).get("repository")


    def get_login_token(self):
        AWSClient().login(self.env_name)
        registry_ids = [str(aws_accounts[self.env_name])]
        return AWSClient().ecr.get_authorization_token(registryIds=registry_ids)["authorizationData"][0]

