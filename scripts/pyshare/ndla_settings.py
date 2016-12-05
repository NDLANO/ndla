# coding=utf-8
"""
General settings for use in NDLA-scripts
"""

import os

aws_accounts = {'prod': 950645517739,
                'staging': 360689109834,
                'test': 784120951859}

ndla_deploy_path = os.environ.get("NDLA_DEPLOY")
ndla_home_path = os.environ.get("NDLA_HOME")

environments_path = os.path.join(ndla_deploy_path, "environments") if ndla_deploy_path is not None else None
environment_config_path = os.path.join(environments_path, "config") if environments_path is not None else None
secrets_path = os.path.join(environments_path, "secrets") if environments_path is not None else None
snapshot_tag = "SNAPSHOT"
latest_tag = "latest"
local_environment = "local"
test_environment = "test"
staging_environment = "staging"
production_environment = "prod"
all_compose_filename = "all.yml"
routing_file = "routing.yml"

s3_bucket_codedeploy_name = "codedeploy.releases.ndla"
s3_terraform_state_files_name = "terraform-state-files.ndla"

migration_user = "knowit"
migration_host = "ndlap4knowit01v.ndlap4.ndla.no"
migration_releases_directory = "/home/%s/migration-api_releases" % migration_user

def component_environment_path(environment):
    return os.path.join(environments_path, environment)
