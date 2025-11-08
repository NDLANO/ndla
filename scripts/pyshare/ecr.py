import json
from typing import Any, cast

from .ndla_boto3 import AWSClient
from .ndla_settings import aws_accounts


class ECR(object):
    bucket_name = None

    def __init__(self, env_name: str = "prod"):
        self.env_name: str = env_name
        self.region = "eu-central-1"

    def get_repositories(self) -> list[dict[str, Any]]:
        with AWSClient(self.env_name, self.region) as client:
            paginator = client.ecr.get_paginator("describe_repositories")
            repos = []
            for page in paginator.paginate():
                repos.extend(page["repositories"])
            return repos

    def get_images(self, repo: str) -> list[dict[str, Any]]:
        with AWSClient(self.env_name, self.region) as client:
            image_details = []
            paginator = client.ecr.get_paginator("describe_images")
            for page in paginator.paginate(repositoryName=repo):
                image_details.extend(page["imageDetails"])
            return image_details

    def get_image_by_tag(self, repo: str, tag: str) -> dict[str, Any] | None:
        with AWSClient(self.env_name, self.region) as client:
            ecr_client = client.ecr
            try:
                response = ecr_client.describe_images(
                    repositoryName=repo, imageIds=[{"imageTag": tag}]
                )
            except ecr_client.exceptions.ImageNotFoundException:
                return None

            details = response.get("imageDetails", [])
            if not details:
                return None
            return cast(dict[str, Any], details[0])

    def create_repository(self, name: str) -> dict[Any, Any]:
        policy_document = {
            "Version": "2008-10-17",
            "Statement": [
                {
                    "Sid": "adminAccess",
                    "Effect": "Allow",
                    "Principal": {
                        "AWS": [
                            "arn:aws:iam::{account_id}:root".format(account_id=acc_id)
                            for acc_id in set(aws_accounts.values())
                        ]
                    },
                    "Action": [
                        "ecr:GetDownloadUrlForLayer",
                        "ecr:BatchGetImage",
                        "ecr:BatchCheckLayerAvailability",
                        "ecr:DescribeRepositories",
                        "ecr:ListImages",
                        "ecr:DescribeImages",
                    ],
                }
            ],
        }
        with AWSClient(self.env_name, self.region) as client:
            repo = client.ecr.create_repository(repositoryName=name).get("repository")
            client.ecr.set_repository_policy(
                repositoryName=name, policyText=json.dumps(policy_document)
            )
            return cast(dict[Any, Any], repo)

    def get_login_token(self) -> dict[Any, Any]:
        with AWSClient(self.env_name, self.region) as client:
            account_id = aws_accounts[self.env_name]
            registry_ids = [str(account_id)]
            token = client.ecr.get_authorization_token(registryIds=registry_ids)[
                "authorizationData"
            ][0]
            return cast(dict[Any, Any], token)
