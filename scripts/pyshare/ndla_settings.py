# coding=utf-8
"""
General settings for use in NDLA-scripts
"""

from git import Repo

import dotenv
import json
import logging
import os
import subprocess

ndla_deploy_path = os.environ["NDLA_DEPLOY"]
ndla_home_path = os.environ["NDLA_HOME"]
runtime_env = os.environ.get("NDLA_ENVIRONMENT", "local")

encrypted_version_path = os.path.join(ndla_deploy_path, '.decrypted_version')

def __should_attempt_skip_decrypt():
    if not os.path.exists(encrypted_version_path):
        return False
    if os.environ.get("NDLA_ALWAYS_DECRYPT") == 'true':
        return False

    return True


def __decrypt_encrypted_files():
    """Decrypt all files encrypted with blackbox"""
    if os.environ.get("NDLA_DISABLE_DECRYPT") == 'true':
        return

    repo = Repo(path=ndla_deploy_path)
    current_git_version = repo.head.commit.hexsha

    if __should_attempt_skip_decrypt():
        with open(encrypted_version_path) as enc:
            encrypted_version = json.load(enc)
        if encrypted_version.get('version') == current_git_version:
            return

    try:
        subprocess.call(
            ["blackbox_decrypt_all_files"],
            cwd=ndla_deploy_path,
            stdout=open(os.devnull, 'w'),
            stderr=open(os.devnull, 'w'),
            close_fds=True
        )

        with open(encrypted_version_path, 'w') as enc:
            encrypted_version = {'version': current_git_version}
            json.dump(encrypted_version, enc)


    except subprocess.CalledProcessError as e:
        print(
            "Got error when trying to access blackbox. You have it installed? (see the Secrets section of README.md for details)")
        raise e


__decrypt_encrypted_files()

DEPLOY_ENVIRONMENT_FILE = os.path.join(ndla_deploy_path, "config", "secrets", "deploy_environment")
dotenv.load_dotenv(DEPLOY_ENVIRONMENT_FILE)
ORIGINAL_ENV = os.environ.copy()

aws_accounts = {
    'prod': os.environ['PROD_AWS_ACCOUNT_ID'],
    'staging': os.environ['STAGING_AWS_ACCOUNT_ID'],
    'test': os.environ['TEST_AWS_ACCOUNT_ID']
}

environments_path = os.path.join(ndla_deploy_path, "environments") if ndla_deploy_path is not None else None
if environments_path is not None and not os.path.exists(environments_path):
    os.makedirs(environments_path)

config_path = os.path.join(ndla_deploy_path, "config") if ndla_deploy_path is not None else None
secrets_path = os.path.join(config_path, "secrets") if config_path is not None else None
codedeploy_path = os.path.join(config_path, "codedeploy") if config_path is not None else None
local_docker_config_file = os.path.join(config_path, "docker/local/all.yml") if config_path is not None else None
remote_docker_config_folder = os.path.join(config_path, "docker/remote") if config_path is not None else None
kong_config_file = os.path.join(config_path, "api-gateway-config.yml") if config_path is not None else None

charts_path = os.path.join(config_path, "charts") if config_path is not None else None
chart_repo_environment = "test"
chart_repo_name = "ndla-charts"
chart_museum_url = "https://charts.test.api.ndla.no"

dockerhub_username = os.environ["DOCKERHUB_CI_USERNAME"]
dockerhub_travis_token = os.environ["DOCKERHUB_CI_TOKEN"]

terraform_kubernetes_dir = os.path.join(config_path, "terraform/kubernetes") if config_path is not None else None

def terraform_env_dir(env):
    return os.path.join(terraform_kubernetes_dir, env) if config_path is not None else None

batch_path = os.path.join(config_path, "batch") if config_path is not None else None
cloud_spoling_source_code_directory = os.path.join(config_path, "batch/src") if config_path is not None else None
snapshot_tag = "SNAPSHOT"
latest_tag = "latest"
local_environment = "local"
production_environment = "prod"
ndla_allowed_hosts = ["*.ndla.no", "api-gateway.ndla-local", "api-gateway"]
local_allowed_hosts = ["localhost", "local.ndla.no", "api-gateway.ndla-local", "api-gateway"]
kubernetes_domain = "default.svc.cluster.local"

migration_db_source = "red"
grafana_host = "test.api.ndla.no/monitoring"
grafana_username = os.environ['NDLA_GRAFANA_USERNAME']
grafana_password = os.environ['NDLA_GRAFANA_PASSWORD']

ndla_brightcove_account_id = os.environ['BRIGHTCOVE_ACCOUNT_ID']
ndla_brightcove_player_id = os.environ['BRIGHTCOVE_PLAYER_ID']
brightcove_api_client_id = os.environ['BRIGHTCOVE_API_CLIENT_ID']
brightcove_api_client_secret = os.environ['BRIGHTCOVE_API_CLIENT_SECRET']

auth0_config_file = os.path.join(config_path, "auth0-config.yml") if config_path is not None else os.path.join(
    os.path.realpath('.'), "pyshare/auth0-config.yml")
auth0_jwt_key_claim_name = "azp"

github_token_for_travis_release = os.environ['GITHUB_TOKEN_FOR_TRAVIS_RELEASE']

travis_api_token = os.environ['TRAVIS_API_TOKEN']
travis_aws_release_client_id = os.environ['TRAVIS_AWS_RELEASE_CLIENT_ID']
travis_aws_release_client_secret = os.environ['TRAVIS_AWS_RELEASE_CLIENT_SECRET']

nexus_releases = os.environ['NEXUS_RELEASES']
nexus_snapshots = os.environ['NEXUS_SNAPSHOTS']

ndla_slack_token = os.environ['NDLA_SLACK_TOKEN']
ndla_slack_username = os.environ['NDLA_SLACK_USERNAME']
ndla_backend_services = ["article-api", "audio-api", "concept-api", "draft-api", "frontpage-api", "image-api", "learningpath-api", "oembed-proxy", "search-api"]

common_configmap_name = "common"  # a configmap containing configuration common for all components

# If a chart appears in this dictionary it will only be (initially) deployed in the environment it is specified under.
specific_env_deployments = {
    "test": ["ndla-chartmuseum"],
    "otherwise-managed": [
        # "otherwise-managed" means that chart should not be deployed by script in any environment
        # Usually deployed by terraform
        "ndla-ingress",
        "ndla-cert-manager",
        "linkerd-dashboard-ingress"
    ]
}

# If a chart appears in this dictionary, deployment will be refused in the environment it is specified under.
blacklisted_deployments = {
    "example-env": [
        "example-api"
    ]
}

custom_components = ["postgres", "redis"]


def ndla_frontend_host(env):
    return "ndla.no" if env == "prod" else "{}.ndla.no".format(env)


def cloud_spoling_s3_bucket(env):
    return "{env}-spoling.ndla".format(env=env)


def static_s3_bucket():
    return "statisk.ndla.no"


def aws_spole_batch_job_que_name(env):
    return "{}-ndla-batch-job-queue".format(env)


def import_client_creds(env):
    if env == "prod" or env == "ff":
        return os.environ['PROD_IMPORT_CLIENT_ID'], os.environ['PROD_IMPORT_CLIENT_SECRET']
    elif env == "staging":
        return os.environ['STAGING_IMPORT_CLIENT_ID'], os.environ['STAGING_IMPORT_CLIENT_SECRET']
    else:
        return os.environ['TEST_IMPORT_CLIENT_ID'], os.environ['TEST_IMPORT_CLIENT_SECRET']


def ___setup_logging():
    if runtime_env != "local":
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        return logger


logger = ___setup_logging()
