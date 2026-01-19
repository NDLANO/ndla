import json
import os
from typing import cast

from ratelimit import limits  # type: ignore[import-untyped]

from .internal.Users import Users
from .. import ndla_settings as settings
from ..ApiClientWithAuth import ApiClientWithAuth
from ..onepassword.util.onepasswordfile import OnePasswordFile


class Auth0(ApiClientWithAuth):
    def __init__(self, management_audience: str, base_url: str, env: str):
        secrets = self.read_secrets(env)
        ApiClientWithAuth.__init__(
            self,
            base_url,
            secrets["management_client_id"],
            secrets["management_client_secret"],
            management_audience,
            base_url,
        )

        ONE_SECOND = 1
        rate_limit_for_env = {
            "prod": 2,
            "staging": 2,
            "test": 2,
        }
        ratelimit = rate_limit_for_env.get(env) or rate_limit_for_env["test"]
        ratelimiter = limits(ratelimit, period=ONE_SECOND)

        self.env = env
        self.users: Users = Users.with_rate_limiter(self, ratelimiter)

    def read_secrets(self, env: str) -> dict[str, str]:
        file = OnePasswordFile(
            os.path.join(
                settings.ndla_deploy_path,
                "scripts/pyshare/auth0/auth0_management_secrets.json",
            )
        )
        content = file.content
        secrets = cast(dict[str, dict[str, str]], json.loads(content))
        return secrets[env]
