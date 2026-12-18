"""
General settings for use in NDLA-scripts
"""

import os

from .ndla_paths import ndla_deploy_path as _ndla_deploy_path
from .ndla_paths import ndla_home_path as _ndla_home_path
from .ndla_paths import runtime_env as _runtime_env
from .test_utils import is_pytest

ndla_deploy_path: str = _ndla_deploy_path
ndla_home_path: str = _ndla_home_path
runtime_env: str = _runtime_env
is_kubernetes: bool = os.environ.get("NDLA_IS_KUBERNETES") is not None


def get_env(var_name: str) -> str:
    """Function to get environment variables, raises error if not found.
    If running in pytest and variable is not found, returns TEST-{var_name} instead."""
    value = os.environ.get(var_name)
    if value is None:
        if is_pytest():
            return f"TEST-{var_name}"
        raise OSError(f"Missing required environment variable: {var_name}")
    return value


ORIGINAL_ENV = os.environ.copy()

aws_accounts: dict[str, str] = {
    "prod": get_env("PROD_AWS_ACCOUNT_ID"),
    "staging": get_env("STAGING_AWS_ACCOUNT_ID"),
    "test": get_env("TEST_AWS_ACCOUNT_ID"),
}

environments_path = os.path.join(ndla_deploy_path, "environments")
if not os.path.exists(environments_path):
    os.makedirs(environments_path)

config_path = os.path.join(ndla_deploy_path, "config")
secrets_path = os.path.join(config_path, "secrets")
local_docker_config_file_path = os.path.join(config_path, "docker/local/all.yml")

remote_docker_config_folder = os.path.join(config_path, "docker/remote")

tofu_dir = os.path.join(ndla_deploy_path, "infra")
tofu_live_dir = os.path.join(tofu_dir, "live")

worker_ssh_private_key_file = os.path.join(
    tofu_dir, "catalog", "modules", "kubernetes", "worker_private_key"
)


snapshot_tag = "SNAPSHOT"
latest_tag = "latest"
local_environments = ["local", "k3d-ndlalocal"]
local_environment = "local"
k3d_environment = "k3d-ndlalocal"
production_environment = "prod"

# User-facing shorthand aliases that expand to canonical environment names.
environment_aliases: dict[str, str] = {"k3d": k3d_environment}
grafana_username = get_env("NDLA_GRAFANA_USERNAME")
grafana_password = get_env("NDLA_GRAFANA_PASSWORD")

ndla_brightcove_account_id = get_env("BRIGHTCOVE_ACCOUNT_ID")
ndla_brightcove_player_id = get_env("BRIGHTCOVE_PLAYER_ID")
brightcove_api_client_id = get_env("BRIGHTCOVE_API_CLIENT_ID")
brightcove_api_client_secret = get_env("BRIGHTCOVE_API_CLIENT_SECRET")

auth0_config_file = os.path.join(config_path, "auth0-config.yml")
auth0_jwt_key_claim_name = "azp"

ci_aws_release_client_id = os.environ.get("CI_AWS_RELEASE_CLIENT_ID")
ci_aws_release_client_secret = os.environ.get("CI_AWS_RELEASE_CLIENT_SECRET")

ndla_slack_token = os.environ.get("NDLA_SLACK_TOKEN")
ndla_slack_username = os.environ.get("NDLA_SLACK_USERNAME")
ndla_backend_services = [
    "article-api",
    "audio-api",
    "concept-api",
    "draft-api",
    "frontpage-api",
    "image-api",
    "learningpath-api",
    "myndla-api",
    "oembed-proxy",
    "search-api",
]

monorepo_components: dict[str, list[str]] = {
    "backend": [
        "article-api",
        "audio-api",
        "concept-api",
        "draft-api",
        "frontpage-api",
        "image-api",
        "learningpath-api",
        "myndla-api",
        "oembed-proxy",
        "search-api",
        "taxonomy-api",
    ],
    "frontend": [
        "api-documentation",
        "editorial-frontend",
        "graphql-api",
        "mcp-server",
        "ndla-frontend",
    ],
}

custom_components = ["postgres", "valkey", "search-engine"]

non_local_db_components = ["edlib-hub"]


_MONOREPO_DIR_NAMES = ("ndla", "code")


def _looks_like_monorepo(path: str) -> bool:
    return os.path.isdir(os.path.join(path, "backend")) and os.path.isdir(
        os.path.join(path, "frontend")
    )


def _resolve_monorepo_root() -> str | None:
    override = os.environ.get("NDLA_MONOREPO")
    if override:
        candidate = (
            override
            if os.path.isabs(override)
            else os.path.join(ndla_home_path, override)
        )
        if not _looks_like_monorepo(candidate):
            raise OSError(
                "You have set `NDLA_MONOREPO` to a none monorepo path. Have you checked out the `NDLANO/ndla` repository at that path?"
            )
        return candidate

    # Use the checkout that the ndla CLI itself runs from, whatever its directory is called
    deploy_parent = os.path.dirname(os.path.normpath(ndla_deploy_path))
    if _looks_like_monorepo(deploy_parent):
        return deploy_parent

    for name in _MONOREPO_DIR_NAMES:
        candidate = os.path.join(ndla_home_path, name)
        if _looks_like_monorepo(candidate):
            return candidate
    return None


monorepo_root: str | None = _resolve_monorepo_root()


def resolve_environment(environment: str) -> str:
    """Expand a known environment alias (e.g. 'k3d' -> 'k3d-ndlalocal').

    Unknown names are returned unchanged, so this is safe to apply to any
    user-supplied environment argument."""
    return environment_aliases.get(environment, environment)


def ndla_frontend_host(env: str) -> str:
    return "ndla.no" if env == "prod" else f"{env}.ndla.no"


def ndla_api_host(env: str) -> str:
    return "api.ndla.no" if env == "prod" else f"api.{env}.ndla.no"


def static_s3_bucket() -> str:
    return "statisk.ndla.no"


def import_client_creds(env: str) -> tuple[str, str]:
    if env == "prod":
        return (
            os.environ["PROD_IMPORT_CLIENT_ID"],
            os.environ["PROD_IMPORT_CLIENT_SECRET"],
        )
    elif env == "staging":
        return (
            os.environ["STAGING_IMPORT_CLIENT_ID"],
            os.environ["STAGING_IMPORT_CLIENT_SECRET"],
        )
    else:
        return (
            os.environ["TEST_IMPORT_CLIENT_ID"],
            os.environ["TEST_IMPORT_CLIENT_SECRET"],
        )
