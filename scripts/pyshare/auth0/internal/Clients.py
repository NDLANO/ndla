from __future__ import annotations
from typing import TYPE_CHECKING, Any

import dacite

from .RateLimiter import RateLimiter, _ratelimit_me
from .clients_models import ClientResponse

if TYPE_CHECKING:
    from ..Auth0 import Auth0


class Clients(RateLimiter):
    def __init__(self, client: Auth0):
        self.client = client

    @_ratelimit_me
    def get_all(self, fields: list[str] | None = None) -> list[ClientResponse]:
        params = {}
        if fields:
            params["fields"] = ",".join(fields)

        resp = self.client.get("/api/v2/clients", params=params)
        if resp.status_code != 200:
            raise Exception(
                "Error fetching clients. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )

        responses = []
        for server in resp.json():
            r = dacite.from_dict(
                ClientResponse,
                server,
                config=dacite.Config(strict=False),
            )
            responses.append(r)
        return responses

    @_ratelimit_me
    def delete(self, client_id: str) -> None:
        resp = self.client.delete("/api/v2/clients/{id}".format(id=client_id))
        if resp.status_code != 204:
            raise Exception(
                "Error deleting client. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def create(self, name: str) -> None:
        resp = self.client.post("/api/v2/clients", data={"name": name})
        if resp.status_code != 201:
            raise Exception(
                "Error creating client '{}'. Received status {} and response {}".format(
                    name, resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def update(
        self,
        client_id: str,
        jwt_lifetime_seconds: int,
        jwt_algorithm: str,
        description: str,
        app_type: str,
        token_endpoint_auth_method: str,
        callbacks: list[Any],
        allowed_logout_urls: list[str],
        allowed_cors_origins: list[str],
        grant_types: list[Any],
        allowed_web_origins: list[str],
        addons: dict[Any, Any],
    ) -> None:
        resp = self.client.patch(
            "/api/v2/clients/{id}".format(id=client_id),
            {
                "jwt_configuration": {
                    "lifetime_in_seconds": jwt_lifetime_seconds,
                    "alg": jwt_algorithm,
                },
                "description": description,
                "app_type": app_type,
                "token_endpoint_auth_method": token_endpoint_auth_method,
                "callbacks": callbacks,
                "allowed_logout_urls": allowed_logout_urls,
                "allowed_origins": allowed_cors_origins,
                "grant_types": grant_types,
                "web_origins": allowed_web_origins,
                "addons": addons,
            },
        )
        if resp.status_code != 200:
            raise Exception(
                "Error updating client '{}'. Received status {} and response {}".format(
                    client_id, resp.status_code, resp.json()
                )
            )
