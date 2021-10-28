# coding=utf-8
"""
General settings for use in NDLA-scripts
"""

import os
import logging

aws_accounts = {
    'prod': 950645517739,
    'ff': 950645517739,
    'staging': 360689109834,
    'test': 784120951859
}

ORIGINAL_ENV = os.environ.copy()

ndla_deploy_path = os.environ.get("NDLA_DEPLOY")
ndla_home_path = os.environ.get("NDLA_HOME")
runtime_env = os.environ.get("NDLA_ENVIRONMENT", "local")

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

dockerhub_username = "ndlaknowit"
dockerhub_travis_token = "***REMOVED***"

terraform_kubernetes_dir = os.path.join(config_path, "terraform/kubernetes") if config_path is not None else None


def terraform_env_dir(env):
    return os.path.join(terraform_kubernetes_dir, env) if config_path is not None else None


batch_path = os.path.join(config_path, "batch") if config_path is not None else None
cloud_spoling_source_code_directory = os.path.join(config_path, "batch/src") if config_path is not None else None
snapshot_tag = "SNAPSHOT"
latest_tag = "latest"
local_environment = "local"
production_environment = "prod"
ff_environment = "ff"
ndla_allowed_hosts = ["*.ndla.no", "api-gateway.ndla-local", "api-gateway"]
local_allowed_hosts = ["localhost", "local.ndla.no", "api-gateway.ndla-local", "api-gateway"]
route53_top_domain = "api.ndla.no."
kubernetes_domain = "default.svc.cluster.local"

s3_bucket_codedeploy_name = "codedeploy.releases.ndla"
s3_bucket_terraform_state_files_name = "terraform-state-files.ndla"

migration_user = "knowit"
migration_host = "ndlap4knowit01v.ndlap4.ndla.no"
migration_db_source = "red"
migration_releases_directory = "/home/%s/migration-api_releases" % migration_user

grafana_host = "test.api.ndla.no/monitoring"

ndla_brightcove_account_id = 4806596774001
ndla_brightcove_player_id = "BkLm8fT"
ndla_brightcove_player_id = "oB5bDFv99"
brightcove_api_client_id = "***REMOVED***"
brightcove_api_client_secret = "***REMOVED***"

auth0_config_file = os.path.join(config_path, "auth0-config.yml") if config_path is not None else os.path.join(
    os.path.realpath('.'), "pyshare/auth0-config.yml")
auth0_jwt_key_claim_name = "azp"

pact_broker_url = "https://ndla.pact.dius.com.au"
pact_broker_username = "adbnos7AI27Xpfm70HmOvSGZhpggkd"
pact_broker_password = "***REMOVED***"
pact_broker_writeusername = "KNRXVuMCUhmoyRJcvISSI9ker5uTIDHk"
pact_broker_writepassword = "***REMOVED***"
github_token_for_travis_release = "***REMOVED***"

travis_api_token = "***REMOVED***"
travis_aws_release_client_id = "***REMOVED***"
travis_aws_release_client_secret = "***REMOVED***"

nexus_releases = "https://nexus.knowit.no/nexus/content/repositories/ndla-releases/"
nexus_snapshots = "https://nexus.knowit.no/nexus/content/repositories/ndla-snapshots/"

ndla_slack_token = "***REMOVED***"
ndla_slack_username = "knowit-deploy"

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
        return "***REMOVED***", "***REMOVED***"
    elif env == "staging":
        return "***REMOVED***", "***REMOVED***"
    else:
        return "***REMOVED***", "***REMOVED***"


def ___setup_logging():
    if runtime_env != "local":
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        return logger


logger = ___setup_logging()
