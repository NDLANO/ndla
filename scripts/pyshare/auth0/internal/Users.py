from __future__ import annotations
import os
from typing import TYPE_CHECKING, cast, Any

from .RateLimiter import RateLimiter, _ratelimit_me

if TYPE_CHECKING:
    from ..Auth0 import Auth0


class Users(RateLimiter):
    def __init__(self, client: Auth0):
        self.client = client

    def __url(self, id: str | None = None) -> str:
        if id:
            return "/api/v2/users/{id}".format(id=id)
        return "/api/v2/users"

    @_ratelimit_me
    def search_users(
        self,
        query: str,
        include_totals: bool = False,
        page: int = 0,
        page_size: int = 50,
    ) -> dict[Any, Any]:
        search_params = {
            "q": query,
            "search_engine": "v3",
            "include_totals": str(include_totals).lower(),
            "page": page,
            "per_page": page_size,
        }
        resp = self.client.get(self.__url(), params=search_params)
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error getting users. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )
        return cast(dict[Any, Any], resp.json())

    @_ratelimit_me
    def get_user_by_email(self, search_params: dict[Any, Any]) -> dict[Any, Any]:
        search_params_dict = {
            "fields": search_params.get("fields"),
            "include_fields": search_params.get("include_fields"),
            "email": search_params.get("email"),
        }
        resp = self.client.get("/api/v2/users-by-email", params=search_params_dict)
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error getting users. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )
        return cast(dict[Any, Any], resp.json())

    @_ratelimit_me
    def update(self, user_id: str, user_data: dict[Any, Any]) -> dict[Any, Any]:
        resp = self.client.patch(
            self.__url(user_id), {"app_metadata": user_data["app_metadata"]}
        )
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error getting users. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )
        return cast(dict[Any, Any], resp.json())

    @_ratelimit_me
    def remove_roles_from_user(self, user_id: str, roles: list[Any]) -> None:
        resp = self.client.delete(
            self.__url(os.path.join(user_id, "roles")), {"roles": roles}
        )
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error removing roles from user. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )
