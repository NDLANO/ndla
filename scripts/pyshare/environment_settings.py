
# coding=utf-8
"""
General settings for the amazon-environment of NDLA
"""

import os

ndla_deploy_path = os.environ.get("NDLA_DEPLOY")
ndla_home_path = os.environ.get("NDLA_HOME")

environments_path = os.path.join(ndla_deploy_path, "environments") if ndla_deploy_path != None else None


