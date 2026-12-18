import os
from pathlib import Path

ndla_cli_path = str(Path(__file__).resolve().parents[2])
ndla_home_path = os.environ["NDLA_HOME"]
runtime_env = os.environ.get("NDLA_ENVIRONMENT", "local")

DEPLOY_ENVIRONMENT_FILE = os.path.join(
    ndla_cli_path, "config", "secrets", "deploy_environment"
)
