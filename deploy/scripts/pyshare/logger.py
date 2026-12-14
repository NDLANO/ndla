import logging
import os

runtime_env = os.environ.get("NDLA_ENVIRONMENT", "local")


def ___setup_logging() -> logging.Logger | None:
    if runtime_env != "local":
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        return logger
    return None


logger = ___setup_logging()
