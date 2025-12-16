from typing import Callable

from ..componentinfo import ComponentInfo
from ..deploy_helpers.notifications import DeploymentInfo
from ..ndla_utils import error_message
from .cloudfront_cache_invalidation_hook import _invalidate_frontend_cloudfront

# Post-deploy hooks allow running follow-up actions for a specific component
# after a successful deploy (e.g. cache invalidation).
PostDeployHook = Callable[[ComponentInfo, DeploymentInfo | None], None]

_post_deploy_hooks: dict[str, list[PostDeployHook]] = {
    "ndla-frontend": [_invalidate_frontend_cloudfront]
}


def run_post_deploy_hooks(
    component_info: ComponentInfo, deploy_info: DeploymentInfo | None
) -> None:
    hooks = _post_deploy_hooks.get(component_info.component_name, [])
    for hook in hooks:
        try:
            hook(component_info, deploy_info)
        except Exception as exc:
            error_message(
                f"Post-deploy hook '{hook.__name__}' failed for {component_info.component_name}: {exc}"
            )
