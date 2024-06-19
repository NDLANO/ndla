from __future__ import annotations
import math
import os
from dataclasses import asdict
from typing import Any

import dacite

from .RateLimiter import RateLimiter, _ratelimit_me
from .roles_models import RoleResponse, PermissionResponse
from typing import TYPE_CHECKING

from .users_models import RoleUserPage, RoleUser
from ..models import Auth0Role

if TYPE_CHECKING:
    from ..Auth0 import Auth0


class Roles(RateLimiter):
    def __init__(self, client: Auth0):
        self.client = client

    def __url(self, id: str | None = None) -> str:
        if id:
            return "/api/v2/roles/{id}".format(id=id)
        return "/api/v2/roles"

    @_ratelimit_me
    def get_roles(self) -> list[RoleResponse]:
        resp = self.client.get(self.__url())
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error getting roles. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )
        result = []
        for role in resp.json():
            r = dacite.from_dict(RoleResponse, role, config=dacite.Config())
            result.append(r)
        return result

    @_ratelimit_me
    def create(self, role: Auth0Role) -> RoleResponse:
        resp = self.client.post(
            self.__url(),
            {
                "name": role.name,
                "description": role.description,
            },
        )
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error creating role '{}'. Received status {} and response {}".format(
                    role.name, resp.status_code, resp.json()
                )
            )
        return dacite.from_dict(RoleResponse, resp.json(), config=dacite.Config())

    @_ratelimit_me
    def update(self, role_id: str, role: Auth0Role) -> RoleResponse:
        resp = self.client.patch(
            self.__url(role_id),
            {
                "name": role.name,
                "description": role.description,
            },
        )
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error updating role with id {}. Received status {} and response {}".format(
                    role_id, resp.status_code, resp.json()
                )
            )
        return dacite.from_dict(RoleResponse, resp.json(), config=dacite.Config())

    @_ratelimit_me
    def delete(self, role_id: str) -> None:
        resp = self.client.delete(self.__url(role_id))
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error deleting role with id {}. Received status {} and response {}".format(
                    role_id, resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def get_permissions_from_role(self, role_id: str) -> list[PermissionResponse]:
        resp = self.client.get(self.__url(os.path.join(role_id, "permissions")))
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error getting permissions with role id {}. Received status {} and response {}".format(
                    role_id, resp.status_code, resp.json()
                )
            )
        result = []
        for permission in resp.json():
            r = dacite.from_dict(PermissionResponse, permission, config=dacite.Config())
            result.append(r)
        return result

    @_ratelimit_me
    def add_permissions_to_role(
        self, role_id: str, permissions: list[PermissionResponse]
    ) -> None:
        resp = self.client.post(
            self.__url(os.path.join(role_id, "permissions")),
            {"permissions": [asdict(p) for p in permissions]},
        )
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error adding permissions to role with id {}. Received status {} and response {}".format(
                    role_id, resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def remove_permissions_from_role(
        self, role_id: str, permissions: list[PermissionResponse]
    ) -> None:
        resp = self.client.delete(
            self.__url(os.path.join(role_id, "permissions")),
            {"permissions": [p.to_dict() for p in permissions]},
        )
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error adding permissions to role with id {}. Received status {} and response {}".format(
                    role_id, resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def assign_users_to_role(self, role_id: str, users: Any) -> None:
        resp = self.client.post(
            self.__url(os.path.join(role_id, "users")), {"users": users}
        )
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error assigning users to role with id {}. Received status {} and response {}".format(
                    role_id, resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def get_user_page(self, url: str, page: int, page_size: int) -> RoleUserPage:
        params = {
            "include_totals": "true",
            "page": page,
            "per_page": page_size,
        }
        resp = self.client.get(url, params=params)
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error getting page of users. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )
        js = resp.json()
        try:
            return dacite.from_dict(RoleUserPage, js, config=dacite.Config())
        except Exception as e:
            print(e)
            import pdb

            pdb.set_trace()
            raise e

    @_ratelimit_me
    def get_users_associated_with_a_role(self, role_id: str) -> list[RoleUser]:
        url = self.__url(os.path.join(role_id, "users"))
        response = self.get_user_page(url, 0, 50)
        result: list[RoleUser] = response.users
        pages = math.ceil(response.total / 50)
        for i in range(1, pages):
            result += self.get_user_page(url, i, 50).users
        return result
