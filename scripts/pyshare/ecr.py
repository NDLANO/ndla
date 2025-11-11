import json
from typing import Any, cast
from typing_extensions import Self

from .ndla_boto3 import AWSClient
from .ndla_settings import aws_accounts


class ECR(object):
    bucket_name = None

    def __init__(self, env_name: str = "prod"):
        self.env_name: str = env_name
        self.region = "eu-central-1"

    def __enter__(self) -> Self:
        self.aws_cli = AWSClient(self.env_name, self.region)
        self.aws_cli.login(override_environment=False)
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.aws_cli.logout()

    def get_repositories(self) -> list[dict[str, Any]]:
        paginator = self.aws_cli.ecr.get_paginator("describe_repositories")
        repos = []
        for page in paginator.paginate():
            repos.extend(page["repositories"])
        return repos

    def get_images(self, repo: str) -> list[dict[str, Any]]:
        image_details = []
        paginator = self.aws_cli.ecr.get_paginator("describe_images")
        for page in paginator.paginate(repositoryName=repo):
            image_details.extend(page["imageDetails"])
        return image_details

    def get_image_by_tag(self, repo: str, tag: str) -> dict[str, Any] | None:
        ecr_client = self.aws_cli.ecr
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
        repo = self.aws_cli.ecr.create_repository(repositoryName=name).get("repository")
        self.aws_cli.ecr.set_repository_policy(
            repositoryName=name, policyText=json.dumps(policy_document)
        )
        return cast(dict[Any, Any], repo)

    def get_login_token(self) -> dict[Any, Any]:
        account_id = aws_accounts[self.env_name]
        registry_ids = [str(account_id)]
        token = self.aws_cli.ecr.get_authorization_token(registryIds=registry_ids)[
            "authorizationData"
        ][0]
        return cast(dict[Any, Any], token)
