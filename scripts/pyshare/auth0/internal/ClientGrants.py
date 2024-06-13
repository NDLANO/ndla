from __future__ import annotations
from typing import TYPE_CHECKING, Any, cast

from .RateLimiter import RateLimiter, _ratelimit_me

if TYPE_CHECKING:
    from ..Auth0 import Auth0


class ClientGrants(RateLimiter):
    def __init__(self, client: Auth0):
        self.client = client

    @_ratelimit_me
    def get_all(self) -> dict[Any, Any]:
        resp = self.client.get("/api/v2/client-grants")
        if resp.status_code != 200:
            raise Exception(
                "Error fetching client grants. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )
        return cast(dict[Any, Any], resp.json())

    @_ratelimit_me
    def create(self, client_id: str, grant_api: str, scope: list[Any]) -> None:
        resp = self.client.post(
            "/api/v2/client-grants",
            data={"client_id": client_id, "audience": grant_api, "scope": scope},
        )
        if resp.status_code != 201:
            raise Exception(
                "Error creating client_grant for '{}'. Received status {} and response {}".format(
                    client_id, resp.status_code, resp.text
                )
            )

    @_ratelimit_me
    def delete(self, client_grant_id: str) -> None:
        resp = self.client.delete(
            "/api/v2/client-grants/{id}".format(id=client_grant_id)
        )
        if resp.status_code != 204:
            raise Exception(
                "Error deleting client grant. Received status {} and response {}".format(
                    resp.status_code, resp.text
                )
            )
