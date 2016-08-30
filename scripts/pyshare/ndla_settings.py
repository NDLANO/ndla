
# coding=utf-8
"""
General settings for use in NDLA-scripts
"""

import os
from termcolor import colored

aws_accounts = {'prodrst': 950645517739}

ndla_deploy_path = os.environ.get("NDLA_DEPLOY")
ndla_home_path = os.environ.get("NDLA_HOME")

environments_path = os.path.join(ndla_deploy_path, "environments") if ndla_deploy_path is not None else None
environments2_path = os.path.join(ndla_deploy_path, "environments2") if ndla_deploy_path is not None else None
codedeploy_path = os.path.join(ndla_deploy_path, "environments2/codedeploy_app") if ndla_deploy_path is not None else None
components_file = "komponenter.yml"
snapshot_tag = "SNAPSHOT"
latest_tag = "latest"
local_environment = "local"
test_environment = "test"
production_environment = "prod"
all_compose_filename = "all.yml"

aws_region = "eu-central-1"
s3_bucket_codedeploy_name = "codedeploy.releases.ndla"


def fail_with_message(message):
    print colored(">>> " + message, "red")
    exit(1)


def verify_environment_variables():
    if ndla_home_path is None:
        fail_with_message("Environment variable $NDLA_HOME not set. Exiting.")

    if ndla_deploy_path is None:
        fail_with_message("Environment variable $NDLA_DEPLOY not set. Exiting.")
