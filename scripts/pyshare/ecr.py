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

        AWSClient().login(self.env_name)
        self.client = AWSClient().ecr("eu-central-1")

    def get_repositories(self):
        repos = self.client.describe_repositories()
        return repos["repositories"]

    def get_images(self, repo):
        resp = self.client.describe_images(repositoryName=repo)
        return resp["imageDetails"]

    def create_repository(self, name):
        policy_document = {
          "Version" : "2008-10-17",
          "Statement" : [ {
            "Sid" : "adminAccess",
            "Effect" : "Allow",
            "Principal" : {
              "AWS": ["arn:aws:iam::{account_id}:root".format(account_id=acc_id) for acc_id in aws_accounts.values()]
            },
            "Action" : [ "ecr:GetDownloadUrlForLayer", "ecr:BatchGetImage", "ecr:BatchCheckLayerAvailability", "ecr:DescribeRepositories", "ecr:ListImages", "ecr:DescribeImages" ]
          } ]
        }
        repo = self.client.create_repository(repositoryName=name).get("repository")
        self.client.set_repository_policy(repositoryName=name, policyText=json.dumps(policy_document))
        return repo


    def get_login_token(self):
        registry_ids = [str(aws_accounts[self.env_name])]
        return self.client.get_authorization_token(registryIds=registry_ids)["authorizationData"][0]

