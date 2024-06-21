from __future__ import annotations

from typing import TYPE_CHECKING

import dacite

from .RateLimiter import RateLimiter, _ratelimit_me
from .resource_server_models import ResourceServerResponse

if TYPE_CHECKING:
    from ..Auth0 import Auth0


class ResourceServer(RateLimiter):
    def __init__(self, client: Auth0):
        self.client = client

    @_ratelimit_me
    def create(self, identifier: str, name: str) -> None:
        resp = self.client.post(
            "/api/v2/resource-servers",
            data={
                "identifier": identifier,
                "name": name,
            },
        )
        if resp.status_code != 201:
            raise Exception(
                "Error creating api '{}'. Received status {} and response {}".format(
                    name, resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def update(
        self,
        id: str,
        name: str,
        signing_alg: str,
        skip_consent_for_verifiable_first_party_clients: bool,
        allow_offline_access: bool,
        token_lifetime: int,
        token_lifetime_for_web: int,
        scopes: list[dict[str, str]],
        enforce_policies: bool,
        token_dialect: str,
    ) -> None:
        resp = self.client.patch(
            "/api/v2/resource-servers/{id}".format(id=id),
            {
                "name": name,
                "signing_alg": signing_alg,
                "skip_consent_for_verifiable_first_party_clients": skip_consent_for_verifiable_first_party_clients,
                "allow_offline_access": allow_offline_access,
                "token_lifetime": token_lifetime,
                "token_lifetime_for_web": token_lifetime_for_web,
                "scopes": scopes,
                "enforce_policies": enforce_policies,
                "token_dialect": token_dialect,
            },
        )
        if resp.status_code != 200:
            raise Exception(
                "Error updating resource server '{}'. Received status {} and response {}".format(
                    name, resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def get_all(self) -> list[ResourceServerResponse]:
        resp = self.client.get("/api/v2/resource-servers")
        if resp.status_code != 200:
            raise Exception(
                "Error getting registered apis. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )

        resource_server_responses = []
        for server in resp.json():
            r = dacite.from_dict(
                ResourceServerResponse,
                server,
                config=dacite.Config(strict=True),
            )
            resource_server_responses.append(r)
        return resource_server_responses

    @_ratelimit_me
    def delete(self, id_: str) -> None:
        resp = self.client.delete("/api/v2/resource-servers/{id}".format(id=id))
        if resp.status_code != 204:
            raise Exception(
                "Error deleting resource server. Received status {} and reponse {}".format(
                    resp.status_code, resp.json()
                )
            )
