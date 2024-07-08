from .. import ndla_settings
from .model.api_gateway_config_models import KongService, UpstreamHost


def apex_domain(env: str) -> str:
    if env == ndla_settings.local_environment:
        return "ndla-local"
    return ndla_settings.kubernetes_domain


def create_upstream_host(env: str, name: str, info: KongService) -> str:
    host = info.upstream_host

    if isinstance(host, str):
        return host

    hostname = info.hostname or name
    fallback = "{}.{}".format(hostname, apex_domain(env))
    if isinstance(host, UpstreamHost):
        return host.get_env(env) or fallback

    return fallback
