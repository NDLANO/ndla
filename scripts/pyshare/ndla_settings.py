# coding=utf-8
"""
General settings for use in NDLA-scripts
"""

import sys
from git import Repo

import dotenv
import json
import logging
import os
import subprocess

ndla_deploy_path = os.environ["NDLA_DEPLOY"]
ndla_home_path = os.environ["NDLA_HOME"]
runtime_env = os.environ.get("NDLA_ENVIRONMENT", "local")


def _is_pytest() -> bool:
    return "PYTEST_CURRENT_TEST" in os.environ or "pytest" in sys.modules


def get_env(var_name: str) -> str:
    """Function to get environment variables, raises error if not found.
    If running in pytest and variable is not found, returns TEST-{var_name} instead."""
    value = os.environ.get(var_name)
    if value is None:
        if _is_pytest():
            return f"TEST-{var_name}"
        raise EnvironmentError(f"Missing required environment variable: {var_name}")
    return value


encrypted_version_path = os.path.join(ndla_deploy_path, ".decrypted_version")


def __should_attempt_skip_decrypt() -> bool:
    if not os.path.exists(encrypted_version_path):
        return False
    if os.environ.get("NDLA_ALWAYS_DECRYPT") == "true":
        return False

    return True


def __decrypt_encrypted_files() -> None:
    """Decrypt all files encrypted with blackbox"""
    if _is_pytest():
        return
    if os.environ.get("NDLA_DISABLE_DECRYPT") == "true":
        return

    repo = Repo(path=ndla_deploy_path)
    current_git_version = repo.head.commit.hexsha

    if __should_attempt_skip_decrypt():
        with open(encrypted_version_path) as enc:
            encrypted_version = json.load(enc)
        if encrypted_version.get("version") == current_git_version:
            return

    try:
        subprocess.call(
            ["blackbox_decrypt_all_files"],
            cwd=ndla_deploy_path,
            stdout=open(os.devnull, "w"),
            stderr=open(os.devnull, "w"),
            close_fds=True,
        )

        with open(encrypted_version_path, "w") as enc:
            encrypted_version = {"version": current_git_version}
            json.dump(encrypted_version, enc)

    except subprocess.CalledProcessError as e:
        print(
            "Got error when trying to access blackbox. You have it installed? (see the Secrets section of README.md for details)"
        )
        raise e


__decrypt_encrypted_files()

DEPLOY_ENVIRONMENT_FILE = os.path.join(
    ndla_deploy_path, "config", "secrets", "deploy_environment"
)
dotenv.load_dotenv(DEPLOY_ENVIRONMENT_FILE)
ORIGINAL_ENV = os.environ.copy()

aws_accounts: dict[str, str] = {
    "prod": get_env("PROD_AWS_ACCOUNT_ID"),
    "staging": get_env("STAGING_AWS_ACCOUNT_ID"),
    "test": get_env("TEST_AWS_ACCOUNT_ID"),
}

environments_path = (
    os.path.join(ndla_deploy_path, "environments")
    if ndla_deploy_path is not None
    else None
)
if environments_path is not None and not os.path.exists(environments_path):
    os.makedirs(environments_path)

config_path = (
    os.path.join(ndla_deploy_path, "config") if ndla_deploy_path is not None else None
)
secrets_path = os.path.join(config_path, "secrets") if config_path is not None else None
local_docker_config_file = (
    os.path.join(config_path, "docker/local/all.yml")
    if config_path is not None
    else None
)
remote_docker_config_folder = (
    os.path.join(config_path, "docker/remote") if config_path is not None else None
)
kong_config_file = (
    os.path.join(config_path, "api-gateway-config.yml")
    if config_path is not None
    else None
)
kong_local_config_file = (
    os.path.join(ndla_deploy_path, "scripts/pyshare/Kong/locals/kong.yml")
    if config_path is not None
    else None
)

charts_path = os.path.join(config_path, "charts") if config_path is not None else None
chart_repo_environment = "test"
chart_repo_name = "ndla-charts"
chart_museum_url = "https://charts.test.ndla.no"

terraform_kubernetes_dir = (
    os.path.join(config_path, "terraform/kubernetes")
    if config_path is not None
    else None
)

worker_ssh_private_key_file = os.path.join(
    terraform_kubernetes_dir, "kubernetes", "worker_private_key"
)


batch_path = os.path.join(config_path, "batch") if config_path is not None else None
snapshot_tag = "SNAPSHOT"
latest_tag = "latest"
local_environments = ["local", "k3d-ndlalocal"]
local_environment = "local"
production_environment = "prod"
ndla_allowed_hosts = ["*.ndla.no", "api-gateway.ndla-local", "api-gateway"]
local_allowed_hosts = [
    "localhost",
    "local.ndla.no",
    "api-gateway.ndla-local",
    "api-gateway",
]
kubernetes_domain = "default.svc.cluster.local"
grafana_username = get_env("NDLA_GRAFANA_USERNAME")
grafana_password = get_env("NDLA_GRAFANA_PASSWORD")

ndla_brightcove_account_id = get_env("BRIGHTCOVE_ACCOUNT_ID")
ndla_brightcove_player_id = get_env("BRIGHTCOVE_PLAYER_ID")
brightcove_api_client_id = get_env("BRIGHTCOVE_API_CLIENT_ID")
brightcove_api_client_secret = get_env("BRIGHTCOVE_API_CLIENT_SECRET")

auth0_config_file = (
    os.path.join(config_path, "auth0-config.yml")
    if config_path is not None
    else os.path.join(os.path.realpath("."), "pyshare/auth0-config.yml")
)
auth0_jwt_key_claim_name = "azp"

github_token_for_ci_release = os.environ.get("GITHUB_TOKEN_FOR_CI_RELEASE")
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
    "image-api-raw",
    "learningpath-api",
    "myndla-api",
    "oembed-proxy",
    "search-api",
]

# If a chart appears in this dictionary it will only be (initially) deployed in the environment it is specified under.
specific_env_deployments = {
    "test": ["ndla-chartmuseum"],
    "otherwise-managed": [
        # "otherwise-managed" means that chart should not be deployed by script in any environment
        # Usually deployed by terraform
        "ndla-ingress",
        "ndla-cert-manager",
        "bookstack",
    ],
}

# If a chart appears in this dictionary, deployment will be refused in the environment it is specified under.
blacklisted_deployments = {"example-env": ["example-api"]}

custom_components = ["postgres", "redis"]


def ndla_frontend_host(env: str) -> str:
    return "ndla.no" if env == "prod" else "{}.ndla.no".format(env)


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


def ___setup_logging() -> logging.Logger | None:
    if runtime_env != "local":
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        return logger
    return None


logger = ___setup_logging()
