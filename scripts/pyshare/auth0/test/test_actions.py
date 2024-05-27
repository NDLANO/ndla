import os
from pyshare import ndla_settings as settings
from ..Actions import Actions, ActionDetail


def get_all_registered_actions():
    return {
        "actions": [
            {
                "id": "7b247e83-bdc2-44ba-8c87-006ae2c66560",
                "name": "jonas-tester",
                "supported_triggers": [{"id": "post-login", "version": "v2"}],
                "created_at": "2021-10-20T09:09:46.772036773Z",
                "updated_at": "2021-10-22T09:54:00.760837148Z",
                "code": "(a,b)=>a+b;",
                "dependencies": [],
                "runtime": "node16",
                "status": "built",
                "secrets": [],
            },
            {
                "id": "15267eeb-17ac-4ea3-b96c-fab632e4a824",
                "name": "Link_Accounts",
                "supported_triggers": [{"id": "post-login", "version": "v2"}],
                "created_at": "2021-10-22T10:04:32.874345355Z",
                "updated_at": "2021-10-22T12:26:05.713395350Z",
                "code": "(a,b)=>a+b;",
                "dependencies": [],
                "runtime": "node16",
                "status": "built",
                "secrets": [
                    {"name": "asd", "updated_at": "2021-10-22T11:06:38.536780323Z"}
                ],
            },
            {
                "id": "63b0b600-4b36-42cf-a67b-f9c7cfb7e062",
                "name": "Add_user_name",
                "supported_triggers": [{"id": "post-login", "version": "v2"}],
                "created_at": "2021-11-11T11:21:08.796133629Z",
                "updated_at": "2021-11-12T08:52:18.577831176Z",
                "code": "(a,b)=>a+b;",
                "dependencies": [{"name": "uid-safe", "version": "2.1.5"}],
                "runtime": "node16",
                "status": "built",
                "secrets": [],
            },
        ],
        "total": 3,
    }


def get_action_specs():
    action = {
        "name": "test",
        "runtime": "node16",
        "supported_triggers": [{}],
        "script_path": "test.js",
    }
    script_path = os.path.join(
        settings.ndla_deploy_path,
        "scripts/pyshare/auth0/test/auth0-config-testfile.yml",
    )
    return [
        ActionDetail({**action, "name": "jonas-tester"}, script_path),
        ActionDetail({**action, "name": "deploy_test"}, script_path),
        ActionDetail({**action, "name": "deploy_test2"}, script_path),
    ]


def test_read_actions_from_spec():
    action = Actions("test", "")
    actions = action.read_actions_from_spec(
        os.path.join(
            settings.ndla_deploy_path,
            "scripts/pyshare/auth0/test/auth0-config-testfile.yml",
        )
    )

    assert len(actions) == 2
    assert actions[0].name == "Action1"
    assert actions[0].script == "(a,b)=>a+b;"
    assert actions[0].runtime == "node16"
    assert len(actions[0].dependencies) == 1
    assert actions[0].dependencies[0]["name"] == "uid-safe"
    assert len(actions[0].supported_triggers) == 1
    assert actions[0].supported_triggers[0]["id"] == "post-login"
    assert len(actions[1].dependencies) == 0


def test_create_kill_list():
    action = Actions("test", "")
    action_specs = get_action_specs()
    registered_actions = get_all_registered_actions()["actions"]

    kill_list = action.get_actions_to_delete(registered_actions, action_specs)
    assert len(kill_list) == 2
    assert kill_list[0]["name"] == "Link_Accounts"
    assert kill_list[1]["name"] == "Add_user_name"

    action_specs[1].name = "Add_user_name"
    kill_list = action.get_actions_to_delete(registered_actions, action_specs)
    assert len(kill_list) == 1
    assert kill_list[0]["name"] == "Link_Accounts"


def test_get_supported_bindings():
    action = Actions("test", "")
    action_specs = action.read_actions_from_spec(
        os.path.join(
            settings.ndla_deploy_path,
            "scripts/pyshare/auth0/test/auth0-config-testfile.yml",
        )
    )
    trigger_bindings = action.convert_action_spec_to_auth0_trigger_binding_template(
        action_specs
    )

    assert len(trigger_bindings) == 2
    assert trigger_bindings["post-login"][0]["name"] == "Action1"
    assert trigger_bindings["pre-login"][0]["name"] == "Action2"
