from __future__ import annotations
import json
import os
import time
from typing import TYPE_CHECKING, Any

from ruamel import yaml

from .. import ndla_settings as settings
from ..ndla_utils import info_message, milestone_message
from .Roles import Roles

if TYPE_CHECKING:
    from .Auth0 import Auth0


class ActionDetail:
    def __init__(self, action: dict[str, Any], file: str, env: str):
        config_directory = os.path.dirname(file)
        script_path = os.path.join(config_directory, action["script_path"])

        self.script = open(script_path, "r").read()
        self.name = action.get("name")
        self.runtime = action.get("runtime")
        self.dependencies = action.get("dependencies", [])
        self.supported_triggers: list[dict[str, str]] = action.get(
            "supported_triggers", []
        )
        self.secrets = action.get("secrets", [])
        self.script_override_roles = action.get("script_override_roles", False)

        if action.get("use_auth0_management_secrets"):
            with open(
                os.path.join(
                    settings.ndla_deploy_path,
                    "scripts/pyshare/auth0/auth0_management_secrets.json",
                )
            ) as fp:
                secrets = json.load(fp)
                self.management_secrets = secrets[env]
                for name, values in self.management_secrets.items():
                    self.secrets.append({"name": name, "value": values})

    def __repr__(self) -> str:
        return "{}, {}, {}, {}, {}".format(
            self.name,
            self.runtime,
            self.dependencies,
            self.supported_triggers,
            self.script,
        )


class Actions:
    action_specs: list[ActionDetail] = []
    registered_actions: dict[Any, Any] = {}
    kill_list: list[Any] = []
    keep_list: list[Any] = []

    def __init__(self, env: str, auth0: Auth0):
        self.env = env
        self.auth0 = auth0

    def config(self, dry_run: bool) -> None:
        self.registered_actions = self.auth0.actions.get_actions()
        self.action_specs = self.read_actions_from_spec(settings.auth0_config_file)
        self.kill_list = self.get_actions_to_delete(
            self.registered_actions["actions"], self.action_specs
        )
        self.keep_list = self.get_actions_to_keep(
            self.registered_actions["actions"], self.action_specs
        )

        self.__unbound_actions(dry_run)
        self.__delete_actions_not_in_config(self.kill_list, dry_run)
        self.__initialize_actions(self.action_specs, dry_run)

    def get_actions_to_delete(
        self, registered_actions: list[Any], action_specs: list[Any]
    ) -> list[Any]:
        action_spec_names = [action.name for action in action_specs]
        return [
            action
            for action in registered_actions
            if action.get("name") not in action_spec_names
        ]

    def get_actions_to_keep(
        self, registered_actions: list[Any], action_specs: list[Any]
    ) -> list[Any]:
        action_spec_names = [action.name for action in action_specs]
        registered_actions_names = [
            action["name"]
            for action in registered_actions
            if action.get("name") in action_spec_names
        ]
        return [
            action for action in action_specs if action.name in registered_actions_names
        ]

    def __unbound_actions(self, dry_run: bool) -> None:
        if dry_run:
            info_message(
                f"--- Dry run, keeping actions: {[action.name for action in self.keep_list]} ---"
            )
        else:
            # This is the only way as of 25.11.21 to unbound actions.
            # We send a list of actions that we want to keep to auth0 and that unbound the other actions.
            self.update_trigger_bindings(self.keep_list, dry_run)

            # Additionally, there is no way as of 03.01.2022 to update action trigger. If the action trigger has been
            # updated we have to unbound that action, delete it and create it again with the new trigger value.
            self.unbound_actions_with_updated_trigger()

    def unbound_actions_with_updated_trigger(self) -> None:
        for local_action in self.action_specs:
            auth0_action = next(
                filter(
                    lambda new_action: local_action.name == new_action["name"],
                    self.registered_actions["actions"],
                ),
                None,
            )
            if (
                auth0_action
                and auth0_action["supported_triggers"]
                != local_action.supported_triggers
            ):
                local_action_triggers = set(
                    [trigger["id"] for trigger in local_action.supported_triggers]
                )
                auth0_action_triggers = set(
                    [trigger["id"] for trigger in auth0_action["supported_triggers"]]
                )
                triggers_to_unbound = auth0_action_triggers - local_action_triggers

                for trigger in triggers_to_unbound:
                    self.auth0.actions.update_trigger_bindings(trigger, [])
                self.kill_list.append(auth0_action)

    def __delete_actions_not_in_config(
        self, actions_to_delete: list[dict[Any, Any]], dry_run: bool
    ) -> None:
        if dry_run:
            info_message(
                f"--- Dry run, actions to delete: {[a.get('name') for a in actions_to_delete]} ---"
            )
        else:
            for action in actions_to_delete:
                self.auth0.actions.delete(action.get("id"))
        self.registered_actions = self.auth0.actions.get_actions()

    def __initialize_actions(
        self, action_specs: list[ActionDetail], dry_run: bool
    ) -> None:
        self.replace_info_in_script(dry_run)
        action_ids = self.create_or_update_actions(action_specs, dry_run)
        self.deploy_actions(action_ids, dry_run)
        self.update_trigger_bindings(action_specs, dry_run)

    def create_or_update_actions(
        self, action_specs: list[ActionDetail], dry_run: bool
    ) -> list[Any]:
        if dry_run:
            info_message("--- Dry run, creating or updating actions ---")
            return []
        else:
            action_ids = []
            registered_actions = self.registered_actions["actions"]
            milestone_message("Creating actions")

            for new_action in action_specs:
                old_action = next(
                    filter(lambda a: a["name"] == new_action.name, registered_actions),
                    None,
                )
                if old_action:
                    action_id = self.auth0.actions.update(
                        old_action.get("id"), new_action
                    )["id"]
                    action_ids.append(action_id)
                else:
                    action_id = self.auth0.actions.create(new_action)["id"]
                    action_ids.append(action_id)

            self.registered_actions = self.auth0.actions.get_actions()
            return action_ids

    def convert_action_spec_to_auth0_trigger_binding_template(
        self, action_specs: list[ActionDetail]
    ) -> dict[str, list[Any]]:
        bindings: dict[str, list[Any]] = {}
        if action_specs:
            for action_spec in action_specs:
                action = {
                    "ref": {"type": "action_name", "value": action_spec.name},
                    "display_name": action_spec.name,
                }
                for trigger in action_spec.supported_triggers:
                    prev_bindings = bindings.get(trigger["id"])
                    if prev_bindings:
                        prev_bindings.append(action)
                        bindings.update({trigger["id"]: prev_bindings})
                    else:
                        bindings.update({trigger["id"]: [action]})

        return bindings

    def update_trigger_bindings(
        self, actions_spec: list[ActionDetail], dry_run: bool
    ) -> None:
        bindings = self.convert_action_spec_to_auth0_trigger_binding_template(
            actions_spec
        )
        if dry_run:
            info_message(
                f"--- Dry run, trigger bindings to update: {[binding_name for binding_name, _ in bindings.items()]} ---"
            )
        else:
            action_triggers = self.auth0.actions.get_triggers()["triggers"]
            current_triggers = [
                trigger for trigger in action_triggers if trigger["status"] == "CURRENT"
            ]  # FIXME: Use version from config :^)
            for trigger in current_triggers:
                trigger_id = trigger["id"]
                payload = bindings.get(trigger_id)
                if payload is not None:
                    self.auth0.actions.update_trigger_bindings(trigger_id, payload)

    def deploy_actions(self, action_ids: list[str], dry_run: bool) -> None:
        if dry_run:
            info_message("--- Dry run, deploying actions ---")
        else:
            milestone_message("Deploying actions")
            self.wait_for_status_transition()
            for action_id in action_ids:
                self.auth0.actions.deploy(action_id)

    def wait_for_status_transition(self) -> None:
        ready_actions_count = 0
        allowed_statuses = ["built", "deployed"]
        actions_data = self.auth0.actions.get_actions()
        while ready_actions_count != actions_data["total"]:
            ready_actions_count = 0
            time.sleep(0.5)
            actions_data = self.auth0.actions.get_actions()
            for action in actions_data["actions"]:
                if action["status"] in allowed_statuses:
                    ready_actions_count += 1

    def replace_info_in_script(self, dry_run: bool) -> None:
        actions = [
            action for action in self.action_specs if action.script_override_roles
        ]
        if dry_run:
            info_message(
                f"--- Dry run, replacing script in actions: {[a.name for a in actions]} ---"
            )
        else:
            spec_roles = Roles(self.env, self.auth0).read_roles_from_spec(
                settings.auth0_config_file, self.env
            )
            auth0_roles = self.auth0.roles.get_roles()
            role_list = self.__get_user_roles_with_permissions(spec_roles, auth0_roles)
            user_list = []
            all_emails = set([email for role in spec_roles for email in role.emails])

            for email in all_emails:
                user_role_ids = []
                roles_with_given_email = [
                    role for role in spec_roles if email in role.emails
                ]
                for role in roles_with_given_email:
                    _role = next(
                        filter(lambda r: r["name"] == role.name, auth0_roles), None
                    )
                    if _role:
                        user_role_ids.append(_role["id"])
                    else:
                        raise Exception(
                            "Role with name: {}, has no ID".format(role.name)
                        )
                user_list.append(f"'{email}':{user_role_ids}")

            for action in actions:
                action.script = action.script.replace(
                    "// Inserting generated role-list from role definitions here",
                    ",\n    ".join(role_list),
                )
                action.script = action.script.replace(
                    "// Inserting generated user-list from role definitions here",
                    ",\n    ".join(user_list),
                )

    def __get_user_roles_with_permissions(
        self, spec_roles: list[Any], auth0_roles: list[Any]
    ) -> list[Any]:
        role_list = []
        for role in spec_roles:
            _role = next(filter(lambda r: r["name"] == role.name, auth0_roles), None)
            if _role:
                role_list.append(
                    f"'{_role['id']}':{[r['permission_name'] for r in role.permissions]}"
                )
            else:
                raise Exception("Role with name: {}, has no ID".format(role.name))
        return role_list

    def read_actions_from_spec(self, file: str) -> list[ActionDetail]:
        actions_spec = []
        with open(file, "r") as stream:
            yml = yaml.safe_load(stream)
            if yml and yml["actions"]:
                actions = yml["actions"]
                for action in actions:
                    actions_spec.append(ActionDetail(action, file, self.env))
        return actions_spec

    def print_config(self) -> None:
        all_actions = self.auth0.actions.get_actions()
        print()
        print("Actions:")
        print(json.dumps(all_actions))
