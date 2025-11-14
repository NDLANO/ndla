import os

ndla_deploy_path = os.environ["NDLA_DEPLOY"]
ndla_home_path = os.environ["NDLA_HOME"]
runtime_env = os.environ.get("NDLA_ENVIRONMENT", "local")
encrypted_version_path = os.path.join(ndla_deploy_path, ".decrypted_version")

DEPLOY_ENVIRONMENT_FILE = os.path.join(
    ndla_deploy_path, "config", "secrets", "deploy_environment"
)
