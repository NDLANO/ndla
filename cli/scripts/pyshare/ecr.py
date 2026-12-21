import json
from types import TracebackType
from typing import Any, Self, cast

from .docker_tags import COMMIT_TAG_PATTERN
from .ndla_boto3 import AWSClient
from .ndla_settings import aws_accounts, latest_tag


class ECR:
    bucket_name: str | None = None

    def __init__(self, env_name: str = "prod"):
        self.env_name: str = env_name
        self.region = "eu-central-1"

    def __enter__(self) -> Self:
        self.aws_cli = AWSClient(self.env_name, self.region)
        self.aws_cli.login(override_environment=False)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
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

    def get_image_by_tag(self, repo: str, tag: list[str]) -> dict[str, Any] | None:
        ecr_client = self.aws_cli.ecr
        try:
            response = ecr_client.describe_images(
                repositoryName=repo, imageIds=[{"imageTag": t} for t in tag]
            )
        except ecr_client.exceptions.ImageNotFoundException:
            return None

        details = response.get("imageDetails", [])
        if not details:
            return None
        return cast(dict[str, Any], details[0])

    def get_tags(self, repo: str) -> list[str]:
        paginator = self.aws_cli.ecr.get_paginator("list_images")
        pages = paginator.paginate(
            repositoryName=repo,
            filter={"tagStatus": "TAGGED"},
            PaginationConfig={"PageSize": 1000},
        )
        return [image["imageTag"] for page in pages for image in page["imageIds"]]

    def get_latest_component_tag(self, component_name: str) -> str:
        """Return a deployable tag for the component matching the preferred branch."""
        preferred_tags: list[str] = ["main", "master"]
        repository = f"ndla/{component_name}"
        skip_tags = self._build_skip_tags(preferred_tags)
        preferred_image = self.get_image_by_tag(repository, preferred_tags)
        tag = self._extract_tag_from_image(preferred_image, skip_tags)
        if tag:
            return tag

        latest_image = self._get_latest_image(repository)
        tag = self._extract_tag_from_image(latest_image, skip_tags)
        if tag:
            return tag

        raise RuntimeError(f"No images found in ECR repository {repository}")

    def _get_latest_image(self, repository: str) -> dict[str, Any] | None:
        images = self.get_images(repository)
        if not images:
            return None
        images.sort(key=lambda x: x["imagePushedAt"], reverse=True)
        return images[0]

    def _extract_tag_from_image(
        self, image: dict[str, Any] | None, skip_tags: set[str]
    ) -> str | None:
        if not image:
            return None
        tags = cast(list[str], image.get("imageTags", []))
        for tag in tags:
            if self._is_valid_candidate(
                tag, skip_tags
            ) and COMMIT_TAG_PATTERN.fullmatch(tag):
                return tag

        for tag in tags:
            if self._is_valid_candidate(tag, skip_tags):
                return tag

        return None

    def _is_valid_candidate(self, tag: str | None, skip_tags: set[str]) -> bool:
        if not tag:
            return False
        return tag not in skip_tags

    def _build_skip_tags(self, preferred_tags: list[str] | None) -> set[str]:
        skip = {latest_tag}
        if preferred_tags:
            skip.update(preferred_tags)
        return skip

    def create_repository(self, name: str) -> dict[Any, Any]:
        policy_document = {
            "Version": "2008-10-17",
            "Statement": [
                {
                    "Sid": "adminAccess",
                    "Effect": "Allow",
                    "Principal": {
                        "AWS": [
                            f"arn:aws:iam::{acc_id}:root"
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
