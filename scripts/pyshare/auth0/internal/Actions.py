from __future__ import annotations
import os
from dataclasses import asdict
from typing import TYPE_CHECKING

import dacite

from .RateLimiter import RateLimiter, _ratelimit_me
from .actions_models import (
    ActionPageResponse,
    ActionResponse,
    TriggerPageResponse,
    UpdateTriggerBindingBody,
)
from ..models import Auth0Action
from ...ndla_utils import warning_message

if TYPE_CHECKING:
    from ..Auth0 import Auth0


class Actions(RateLimiter):
    def __init__(self, client: Auth0):
        self.client = client

    def __url(self, id: str | None = None) -> str:
        if id:
            return "/api/v2/actions/actions/{id}".format(id=id)
        return "/api/v2/actions/actions"

    @_ratelimit_me
    def get_actions(self) -> ActionPageResponse:
        resp = self.client.get(self.__url())
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error getting registered actions. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )

        return dacite.from_dict(ActionPageResponse, resp.json(), config=dacite.Config())

    @_ratelimit_me
    def delete(self, action_id: str) -> None:
        resp = self.client.delete(self.__url(action_id))
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error deleting action with id {}. Received status {} and response {}".format(
                    action_id, resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def create(self, action: Auth0Action) -> ActionResponse:
        resp = self.client.post(
            self.__url(),
            {
                "name": action.name,
                "supported_triggers": [asdict(st) for st in action.supported_triggers],
                "code": action.script,
                "dependencies": [asdict(d) for d in action.dependencies],
                "runtime": action.runtime,
                "secrets": action.get_secrets(self.client.env),
            },
        )
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error creating action '{}'. Received status {} and response {}".format(
                    action.name, resp.status_code, resp.json()
                )
            )
        return dacite.from_dict(ActionResponse, resp.json(), config=dacite.Config())

    @_ratelimit_me
    def update(self, action_id: str, action: Auth0Action) -> ActionResponse:
        resp = self.client.patch(
            self.__url(action_id),
            {
                "name": action.name,
                "code": action.script,
                "dependencies": [asdict(d) for d in action.dependencies],
                "runtime": action.runtime,
                "secrets": action.get_secrets(self.client.env),
            },
        )
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error updating action with id {}. Received status {} and response {}".format(
                    action_id, resp.status_code, resp.json()
                )
            )

        return dacite.from_dict(ActionResponse, resp.json(), config=dacite.Config())

    @_ratelimit_me
    def deploy(self, action_id: str) -> None:
        resp = self.client.post(self.__url(os.path.join(action_id, "deploy")))
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error deploying action with id {}. Received status {} and response {}".format(
                    action_id, resp.status_code, resp.json()
                )
            )

    @_ratelimit_me
    def update_trigger_bindings(
        self, trigger_id: str, bindings: UpdateTriggerBindingBody
    ) -> None:
        data = asdict(bindings)
        resp = self.client.patch(
            f"/api/v2/actions/triggers/{trigger_id}/bindings", data
        )

        if resp.status_code == 404:
            warning_message(
                f"Trigger id: '{trigger_id}' was not found, this is probably because this is the first time you are running the script, otherwise investigate :^)"
            )
            return None
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error updating binding. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )

        return None

    @_ratelimit_me
    def get_triggers(self) -> TriggerPageResponse:
        resp = self.client.get("/api/v2/actions/triggers")
        if resp.status_code not in range(200, 300):
            raise Exception(
                "Error retrieving bindings. Received status {} and response {}".format(
                    resp.status_code, resp.json()
                )
            )

        return dacite.from_dict(
            TriggerPageResponse, resp.json(), config=dacite.Config()
        )
