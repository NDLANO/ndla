from __future__ import annotations
import math
from typing import Any, TYPE_CHECKING

from ruamel import yaml

from .. import ndla_settings as settings
from ..ndla_utils import info_message, milestone_message, get_evenly_spaced_chunks

if TYPE_CHECKING:
    from .Auth0 import Auth0


class RoleDetail:
    def __init__(
        self,
        name: str,
        description: str,
        permissions: list[str],
        emails: list[str],
        api_identifier: str,
    ):
        self.name = name
        self.description = description
        self.permissions = [
            {"resource_server_identifier": api_identifier, "permission_name": p}
            for p in permissions
        ]
        self.emails = emails
        self.api_identifier = api_identifier

    def __repr__(self) -> str:
        return "UserRoleDetail({}, {}, {}, {})".format(
            self.name, self.description, self.permissions, self.emails
        )


class Roles:
    role_specs: list[Any] = []
    registered_roles: list[Any] = []
    kill_list: list[Any] = []
    keep_list: list[Any] = []

    def __init__(self, env: str, auth0: Auth0):
        self.env = env
        self.auth0 = auth0

    def config(self, dry_run: bool) -> None:
        self.registered_roles = self.auth0.roles.get_roles()
        self.role_specs = self.read_roles_from_spec(
            settings.auth0_config_file, self.env
        )
        self.kill_list = self.get_roles_to_delete(
            self.registered_roles, self.role_specs
        )

        self.delete_roles_not_in_config(self.kill_list, dry_run)
        role_dict = self.create_or_update_roles(self.role_specs, dry_run)
        self.remove_old_permissions_and_apply_new_ones_from_config(role_dict, dry_run)
        auth0_users_from_config = self.get_auth0_users_from_config()
        self.connect_roles_to_users(auth0_users_from_config, dry_run)
        self.detach_roles_from_users(dry_run)
        auth0_users_with_permissions = self.get_auth0_users_with_permissions()
        self.update_user_app_metadata_with_permissions(
            auth0_users_with_permissions, dry_run
        )

    def update_user_app_metadata_with_permissions(
        self, users: list[Any], dry_run: bool
    ) -> None:
        if dry_run:
            info_message("--- Dry run, updating user app_metadata with permissions ---")
        else:
            milestone_message("Updating users app_metadata with permissions")
            for user in users:
                roles = [r for r in self.role_specs if user["email"] in r.emails]
                permissions = list(
                    set(
                        [
                            p["permission_name"]
                            for role in roles
                            for p in role.permissions
                        ]
                    )
                )
                user_payload = {
                    "app_metadata": {"permissions": permissions, "isOrWasEdUser": True}
                }
                self.auth0.users.update(user["user_id"], user_payload)

    def detach_roles_from_users(self, dry_run: bool) -> None:
        if dry_run:
            info_message("--- Dry run, detaching roles from users ---")
        else:
            milestone_message("Detaching users from role")
            for role in self.role_specs:
                user_ids = []
                _role = next(
                    filter(lambda r: r.get("name") == role.name, self.registered_roles),
                    None,
                )
                if _role:
                    role_id = _role["id"]
                    users_from_role = self.auth0.roles.get_users_associated_with_a_role(
                        role_id
                    )
                    emails_from_auth0 = set([user["email"] for user in users_from_role])
                    emails_from_config = set(role.emails)
                    emails_to_detach = emails_from_auth0 ^ emails_from_config

                    for email in emails_to_detach:
                        auth0_users = self.auth0.users.get_user_by_email(
                            {"email": email}
                        )
                        if auth0_users:
                            for user in auth0_users:
                                user_ids.append(user["user_id"])

                    for user_id in user_ids:
                        self.auth0.users.remove_roles_from_user(user_id, [role_id])
                else:
                    raise Exception(
                        "This is a bug of some sort. create_or_update_roles() function should be done "
                        + "executing at this point and create the same amount of Roles in Auth0 that are "
                        + "defined in auth0-config.yaml"
                    )

    def connect_roles_to_users(self, users: list[Any], dry_run: bool) -> None:
        if dry_run:
            info_message(f"--- Dry run, connecting roles to {len(users)} users ---")
        else:
            milestone_message("Connecting roles to users")
            for role in self.role_specs:
                user_ids = []
                _role = next(
                    filter(lambda r: r.get("name") == role.name, self.registered_roles),
                    None,
                )
                if _role:
                    role_id = _role["id"]
                    for email in role.emails:
                        user = next(
                            filter(lambda u: u.get("email") == email, users), None
                        )
                        if user:
                            user_ids.append(user["user_id"])
                    if len(user_ids) > 0:
                        user_ids_chunks = get_evenly_spaced_chunks(user_ids, 100)
                        for chunk in user_ids_chunks:
                            self.auth0.roles.assign_users_to_role(role_id, chunk)
                else:
                    raise Exception(
                        "This is a bug of some sort. create_or_update_roles() function should be done "
                        + "executing at this point and create the same amount of Roles in Auth0 that are "
                        + "defined in auth0-config.yaml"
                    )

    def get_auth0_users_from_config(self) -> list[Any]:
        users = []
        all_emails = set([email for role in self.role_specs for email in role.emails])
        email_strings = self.build_queries(all_emails, 3500)

        for email in email_strings:
            formatted_email = "email:{}".format(email)
            auth0_users = self.auth0.users.search_users(formatted_email)
            users += auth0_users

        return users

    def get_auth0_users_with_permissions(self) -> list[Any]:
        users = []
        auth0_result = self.auth0.users.search_users(
            "app_metadata.isOrWasEdUser:true", include_totals=True, page=0, page_size=0
        )
        pages = math.ceil(auth0_result["total"] / 50)
        for page in range(pages):
            users += self.auth0.users.search_users(
                "app_metadata.isOrWasEdUser:true", page=page, page_size=50
            )

        return users

    def build_queries(
        self, emails: list[str] | set[str], length_boundary: int, email_limit: int = 50
    ) -> list[str]:
        queries = []
        query = ""
        num_mails = 0

        for idx, mail in enumerate(emails):
            start = "" if idx == 0 else " || "
            to_add = f'{start}"{mail}"'

            if (
                len(query) + len(to_add) >= length_boundary
            ) or num_mails >= email_limit:
                queries.append(query)
                query = f'"{mail}"'
                num_mails = 1
            else:
                query += to_add
                num_mails += 1

        queries.append(query)
        return queries

    def get_roles_to_delete(
        self, registered_roles: list[Any], role_specs: list[RoleDetail]
    ) -> list[Any]:
        role_spec_names = [role.name for role in role_specs]
        return [
            role for role in registered_roles if role.get("name") not in role_spec_names
        ]

    def create_or_update_roles(
        self, role_specs: list[Any], dry_run: bool
    ) -> dict[Any, Any]:
        if dry_run:
            info_message("--- Dry run, creating or updating roles ---")
            return {}
        else:
            role_ids_and_content = {}
            milestone_message("Creating roles")

            for new_role in role_specs:
                old_role = next(
                    filter(
                        lambda r: r.get("name") == new_role.name, self.registered_roles
                    ),
                    None,
                )
                if old_role:
                    role_id = self.auth0.roles.update(old_role.get("id"), new_role)[
                        "id"
                    ]
                    role_ids_and_content.update({role_id: new_role})
                else:
                    role_id = self.auth0.roles.create(new_role)["id"]
                    role_ids_and_content.update({role_id: new_role})

            self.registered_roles = self.auth0.roles.get_roles()
            return role_ids_and_content

    def remove_old_permissions_and_apply_new_ones_from_config(
        self, role_dict: dict[Any, Any], dry_run: bool
    ) -> None:
        if dry_run:
            info_message("--- Dry run, applying new permissions from config ---")
        else:
            for role_id, role_content in role_dict.items():
                response = self.auth0.roles.get_permissions_from_role(role_id)
                if len(response) > 0:
                    old_role_permissions = [
                        {
                            "resource_server_identifier": r[
                                "resource_server_identifier"
                            ],
                            "permission_name": r["permission_name"],
                        }
                        for r in response
                    ]
                    self.auth0.roles.remove_permissions_from_role(
                        role_id, old_role_permissions
                    )
                self.auth0.roles.add_permissions_to_role(
                    role_id, role_content.permissions
                )

    def delete_roles_not_in_config(
        self, roles_to_delete: list[dict[Any, Any]], dry_run: bool
    ) -> None:
        if dry_run:
            info_message(
                f"--- Dry run, roles to delete: {[r.get('name') for r in roles_to_delete]} ---"
            )
        else:
            milestone_message("Removing roles not defined in the config-file")
            for role in roles_to_delete:
                self.auth0.roles.delete(role.get("id"))
            self.registered_roles = self.auth0.roles.get_roles()

    def read_roles_from_spec(self, file: str, env: str) -> list[RoleDetail]:
        roles_spec = []
        with open(file, "r") as stream:
            yml = yaml.safe_load(stream)
            if yml and yml["personal_roles"]:
                api_identifier = yml["personal_roles"]["api_identifier"]
                roles: Any = dict(yml["personal_roles"]["roles"])
                for role_name, role_content in roles.items():
                    role_description = role_content.get("description", "")
                    permissions = role_content.get("permissions", {}).get(env)
                    if permissions:
                        emails = role_content.get("emails")
                        roles_spec.append(
                            RoleDetail(
                                role_name,
                                role_description,
                                permissions,
                                emails,
                                api_identifier,
                            )
                        )
        return roles_spec
