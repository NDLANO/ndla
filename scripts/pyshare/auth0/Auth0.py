import json
import os
import subprocess
from typing import Any

from ratelimit import limits, sleep_and_retry  # type: ignore[import]

from .internal.ResourceServer import ResourceServer
from .internal.Clients import Clients
from .internal.ClientGrants import ClientGrants
from .internal.Actions import Actions
from .internal.Roles import Roles
from .internal.Users import Users
from .. import ndla_settings as settings
from ..ApiClientWithAuth import ApiClientWithAuth
from ..ndla_utils import cd, error_message


def _ratelimit_me(func: Any) -> Any:
    func.ratelimit_me = True
    return func


class RateLimiter:
    @classmethod
    def with_rate_limiter(cls, client: Any, ratelimiter: Any) -> Any:
        for key in cls.__dict__.keys():
            func_to_be_wrapped = cls.__dict__[key]
            if getattr(func_to_be_wrapped, "ratelimit_me", False):
                setattr(cls, key, sleep_and_retry(ratelimiter(func_to_be_wrapped)))

        return cls(client)  # type: ignore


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
            "prod": 15,
            "staging": 2,
            "test": 2,
        }
        ratelimit = rate_limit_for_env.get(env) or rate_limit_for_env["test"]
        ratelimiter = limits(ratelimit, period=ONE_SECOND)

        self.resource_server = ResourceServer.with_rate_limiter(self, ratelimiter)
        self.clients = Clients.with_rate_limiter(self, ratelimiter)
        self.client_grants = ClientGrants.with_rate_limiter(self, ratelimiter)
        self.actions = Actions.with_rate_limiter(self, ratelimiter)
        self.roles = Roles.with_rate_limiter(self, ratelimiter)
        self.users = Users.with_rate_limiter(self, ratelimiter)

    def read_secrets(self, env: str) -> dict:
        filepath = "scripts/pyshare/auth0/auth0_management_secrets.json"
        with cd(settings.ndla_deploy_path):
            try:
                content = subprocess.check_output(
                    "blackbox_cat {}".format(filepath),
                    shell=True,
                    stderr=open(os.devnull, "w"),
                    close_fds=True,
                )
            except subprocess.CalledProcessError as e:
                error_message(
                    "Got error when trying to access blackbox. You have it installed? (see the Secrets section of ReadMe.md for details)"
                )
                raise e

        return json.loads(content)[env]
