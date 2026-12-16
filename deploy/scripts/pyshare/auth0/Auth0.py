from ratelimit import limits  # type: ignore[import-untyped]

from ..ApiClientWithAuth import ApiClientWithAuth
from ..onepassword.util.onepasswordfile import onepassword_reference_string
from .internal.Users import Users


class Auth0(ApiClientWithAuth):
    def __init__(self, management_audience: str, base_url: str, env: str):
        client_id = onepassword_reference_string(
            f"op://320-NDLA/Auth0 Management Client - {env}/username"
        )
        client_secret = onepassword_reference_string(
            f"op://320-NDLA/Auth0 Management Client - {env}/credential"
        )

        ApiClientWithAuth.__init__(
            self,
            base_url,
            client_id,
            client_secret,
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
