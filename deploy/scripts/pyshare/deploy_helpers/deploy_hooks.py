from collections.abc import Callable

from ..componentinfo import ComponentInfo
from ..deploy_helpers.notifications import DeploymentInfo
from ..ndla_utils import error_message
from .cloudfront_cache_invalidation_hook import (
    _invalidate_backend_cloudfront,
    _invalidate_frontend_cloudfront,
)
from .notifications import post_grafana_annotation, send_ndla_slack_message_hook

# Post-deploy hooks allow running follow-up actions for a specific component
# after a successful deploy (e.g. cache invalidation).
PostDeployHook = Callable[[ComponentInfo, DeploymentInfo], None]

"""Component specific post-deploy hooks."""
_post_deploy_hooks: dict[str, list[PostDeployHook]] = {
    "ndla-frontend": [_invalidate_frontend_cloudfront],
    "article-api": [_invalidate_backend_cloudfront],
    "audio-api": [_invalidate_backend_cloudfront],
    "concept-api": [_invalidate_backend_cloudfront],
    "draft-api": [_invalidate_backend_cloudfront],
    "frontpage-api": [_invalidate_backend_cloudfront],
    "image-api": [_invalidate_backend_cloudfront],
    "learningpath-api": [_invalidate_backend_cloudfront],
    "myndla-api": [_invalidate_backend_cloudfront],
    "oembed-proxy": [_invalidate_backend_cloudfront],
    "search-api": [_invalidate_backend_cloudfront],
    "taxonomy-api": [_invalidate_backend_cloudfront],
}

"""Global hooks that will run for all components after deployment."""
_global_post_deploy_hooks: list[PostDeployHook] = [
    send_ndla_slack_message_hook,
    post_grafana_annotation,
]


def run_post_deploy_hooks(
    component_info: ComponentInfo, deploy_info: DeploymentInfo
) -> None:
    hooks = _post_deploy_hooks.get(component_info.component_name, [])
    hooks.extend(_global_post_deploy_hooks)
    for hook in hooks:
        try:
            hook(component_info, deploy_info)
        except Exception as exc:  # noqa: BLE001
            error_message(
                f"Post-deploy hook '{hook.__name__}' failed for {component_info.component_name}: {exc}"
            )
