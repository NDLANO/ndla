from __future__ import annotations
import json
import time
from typing import TYPE_CHECKING, TypeGuard

from .internal.actions_models import (
    ActionPageResponse,
    ActionResponse,
    TriggerBinding,
    TriggerBindingRef,
    UpdateTriggerBindingBody,
)
from .internal.roles_models import RoleResponse
from .models import Auth0Action, auth0_config_from_config_file, Auth0Role
from ..ndla_utils import info_message, milestone_message
from .Roles import Roles

if TYPE_CHECKING:
    from .Auth0 import Auth0


class Actions:
    action_specs: list[Auth0Action] = []
    registered_actions: ActionPageResponse
    kill_list: list[ActionResponse] = []
    keep_list: list[Auth0Action] = []

    def __init__(self, env: str, auth0: Auth0):
        self.env = env
        self.auth0 = auth0

    def config(self, dry_run: bool) -> None:
        self.registered_actions = self.auth0.actions.get_actions()
        self.action_specs = auth0_config_from_config_file().actions
        self.kill_list = self.get_actions_to_delete(
            self.registered_actions.actions, self.action_specs
        )
        self.keep_list = self.get_actions_to_keep(
            self.registered_actions.actions, self.action_specs
        )

        self.__unbound_actions(dry_run)
        self.__delete_actions_not_in_config(self.kill_list, dry_run)
        self.__initialize_actions(self.action_specs, dry_run)

    def get_actions_to_delete(
        self, registered_actions: list[ActionResponse], action_specs: list[Auth0Action]
    ) -> list[ActionResponse]:
        action_spec_names = [action.name for action in action_specs]
        return [
            action
            for action in registered_actions
            if action.name not in action_spec_names
        ]

    def get_actions_to_keep(
        self, registered_actions: list[ActionResponse], action_specs: list[Auth0Action]
    ) -> list[Auth0Action]:
        action_spec_names = [action.name for action in action_specs]
        registered_actions_names = [
            action.name
            for action in registered_actions
            if action.name in action_spec_names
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

            def compare_action(
                action: ActionResponse,
            ) -> TypeGuard[ActionResponse | None]:
                return action.name == local_action.name

            auth0_action: ActionResponse | None = next(
                filter(
                    compare_action,
                    self.registered_actions.actions,
                ),
                None,
            )
            if (
                auth0_action
                and auth0_action.supported_triggers != local_action.supported_triggers
            ):
                local_action_triggers = set(
                    [trigger.id for trigger in local_action.supported_triggers]
                )
                auth0_action_triggers = set(
                    [trigger.id for trigger in auth0_action.supported_triggers]
                )
                triggers_to_unbound = auth0_action_triggers - local_action_triggers

                for trigger in triggers_to_unbound:
                    self.auth0.actions.update_trigger_bindings(trigger, [])
                self.kill_list.append(auth0_action)

    def __delete_actions_not_in_config(
        self, actions_to_delete: list[ActionResponse], dry_run: bool
    ) -> None:
        if dry_run:
            info_message(
                f"--- Dry run, actions to delete: {[a.name for a in actions_to_delete]} ---"
            )
        else:
            for action in actions_to_delete:
                self.auth0.actions.delete(action.id)
        self.registered_actions = self.auth0.actions.get_actions()

    def __initialize_actions(
        self, action_specs: list[Auth0Action], dry_run: bool
    ) -> None:
        self.replace_info_in_script(dry_run)
        action_ids = self.create_or_update_actions(action_specs, dry_run)
        self.deploy_actions(action_ids, dry_run)
        self.update_trigger_bindings(action_specs, dry_run)

    def create_or_update_actions(
        self, action_specs: list[Auth0Action], dry_run: bool
    ) -> list[str]:
        if dry_run:
            info_message("--- Dry run, creating or updating actions ---")
            return []
        else:
            action_ids = []
            registered_actions = self.registered_actions.actions
            milestone_message("Creating actions")

            for new_action in action_specs:

                def find_action() -> ActionResponse | None:
                    for action in registered_actions:
                        if action.name == new_action.name:
                            return action
                    return None

                old_action = find_action()
                if old_action:
                    updated_action = self.auth0.actions.update(
                        old_action.id, new_action
                    )
                    action_ids.append(updated_action.id)
                else:
                    created_action = self.auth0.actions.create(new_action)
                    action_ids.append(created_action.id)

            self.registered_actions = self.auth0.actions.get_actions()
            return action_ids

    def convert_action_spec_to_auth0_trigger_binding_template(
        self, action_specs: list[Auth0Action]
    ) -> dict[str, list[TriggerBinding]]:
        bindings: dict[str, list[TriggerBinding]] = {}
        if action_specs:
            for action_spec in action_specs:
                binding_ref = TriggerBindingRef(
                    type="action_name", value=action_spec.name
                )
                action = TriggerBinding(
                    ref=binding_ref,
                    display_name=action_spec.name,
                )
                for trigger in action_spec.supported_triggers:
                    prev_bindings = bindings.get(trigger.id)
                    if prev_bindings:
                        prev_bindings.append(action)
                        bindings.update({trigger.id: prev_bindings})
                    else:
                        bindings.update({trigger.id: [action]})

        return bindings

    def update_trigger_bindings(
        self, actions_spec: list[Auth0Action], dry_run: bool
    ) -> None:
        bindings = self.convert_action_spec_to_auth0_trigger_binding_template(
            actions_spec
        )
        if dry_run:
            info_message(
                f"--- Dry run, trigger bindings to update: {[binding_name for binding_name, _ in bindings.items()]} ---"
            )
        else:
            action_triggers = self.auth0.actions.get_triggers().triggers
            current_triggers = [
                trigger for trigger in action_triggers if trigger.status == "CURRENT"
            ]
            for trigger in current_triggers:
                trigger_id = trigger.id
                payload = bindings.get(trigger_id)
                if payload is not None:
                    body = UpdateTriggerBindingBody(bindings=payload)
                    self.auth0.actions.update_trigger_bindings(trigger_id, body)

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
        while ready_actions_count != actions_data.total:
            ready_actions_count = 0
            time.sleep(0.5)
            actions_data = self.auth0.actions.get_actions()
            for action in actions_data.actions:
                if action.status in allowed_statuses:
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
            spec_roles = Roles(self.env, self.auth0).read_roles_from_spec()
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
                        iter([r for r in auth0_roles if r.name == role.name]), None
                    )
                    if _role:
                        user_role_ids.append(_role.id)
                    else:
                        raise Exception(
                            "Role with name: {}, has no ID".format(role.name)
                        )
                user_list.append(f"'{email}':{user_role_ids}")

            def replace_role_list(script: str) -> str:
                return script.replace(
                    "// Inserting generated role-list from role definitions here",
                    ",\n    ".join(role_list),
                )

            def replace_user_list(script: str) -> str:
                return script.replace(
                    "// Inserting generated user-list from role definitions here",
                    ",\n    ".join(user_list),
                )

            for action in actions:
                action.map_script(replace_role_list)
                action.map_script(replace_user_list)

    def __get_user_roles_with_permissions(
        self, spec_roles: list[Auth0Role], auth0_roles: list[RoleResponse]
    ) -> list[str]:
        role_list = []
        for role in spec_roles:
            _role = next(iter([r for r in auth0_roles if r.name == role.name]), None)
            if _role:
                role_list.append(f"'{_role.id}':{role.permissions.get(self.env, [])}")
            else:
                raise Exception("Role with name: {}, has no ID".format(role.name))
        return role_list

    def print_config(self) -> None:
        all_actions = self.auth0.actions.get_actions()
        print()
        print("Actions:")
        print(json.dumps(all_actions))
