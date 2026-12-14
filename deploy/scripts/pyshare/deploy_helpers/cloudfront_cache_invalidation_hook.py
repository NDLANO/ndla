import time
from typing import Any, cast

from .. import ndla_settings as settings
from ..componentinfo import ComponentInfo
from ..deploy_helpers.notifications import DeploymentInfo
from ..ndla_boto3 import AWSClient
from ..ndla_utils import info_message, warning_message


def _find_distribution_id(
    cloudfront_client: Any, candidate_aliases: set[str]
) -> str | None:
    paginator = cloudfront_client.get_paginator("list_distributions")
    for page in paginator.paginate():
        distribution_list = page.get("DistributionList", {})
        items: list[Any] = distribution_list.get("Items", []) or []
        for distribution in items:
            aliases = set(distribution.get("Aliases", {}).get("Items", []) or [])
            if candidate_aliases.intersection(aliases):
                return cast(str | None, distribution.get("Id"))
    return None


def _invalidate_cloudfront(
    component_info: ComponentInfo, aliases: set[str], paths: list[str]
) -> None:
    env = component_info.environment
    info_message(
        f"Triggering CloudFront cache invalidation for {component_info.component_name} "
        f"({env}) using aliases: {', '.join(sorted(aliases))}."
    )

    with AWSClient(env, "us-east-1") as aws_client:
        cloudfront = aws_client.cloudfront
        distribution_id = _find_distribution_id(cloudfront, aliases)
        if not distribution_id:
            warning_message(
                "No CloudFront distribution matched the expected aliases; "
                "skipping invalidation."
            )
            return

        caller_reference = f"{component_info.component_name}-{env}-{int(time.time())}"
        cloudfront.create_invalidation(
            DistributionId=distribution_id,
            InvalidationBatch={
                "Paths": {"Quantity": len(paths), "Items": paths},
                "CallerReference": caller_reference,
            },
        )
        info_message(
            f"CloudFront invalidation started for distribution '{distribution_id}'."
        )


def _invalidate_frontend_cloudfront(
    component_info: ComponentInfo, deploy_info: DeploymentInfo
) -> None:
    env = component_info.environment
    if env not in settings.aws_accounts:
        return

    base_host = settings.ndla_frontend_host(env)
    aliases = {base_host, f"www.{base_host}", f"stier.{base_host}"}
    _invalidate_cloudfront(component_info, aliases, ["/*"])


_api_path_prefixes: dict[str, str] = {"taxonomy-api": "/taxonomy"}


def _invalidate_backend_cloudfront(
    component_info: ComponentInfo, deploy_info: DeploymentInfo
) -> None:
    env = component_info.environment
    if env not in settings.aws_accounts:
        return

    name = component_info.component_name
    prefix = _api_path_prefixes.get(name, f"/{name}")
    aliases = {settings.ndla_api_host(env)}
    _invalidate_cloudfront(component_info, aliases, [f"{prefix}/*"])
