import os
import unittest

import pytest
from mock import Mock

from ..Hooks import Hooks, HookDetail
from ....pyshare import ndla_settings as settings


class ReadHooksFromSpecTest(unittest.TestCase):
    hooks = None

    def setup_method(self, method):
        self.hooks = Hooks(Mock())

    def test_read_hooks_from_spec(self):
        self.hooks._Hooks__read_hooks_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        specs = self.hooks.hook_specs
        assert len(specs) == 1
        assert specs[0].name == "test_hook_1"
        assert specs[
                   0].script == "/**\n@param {object} client - information about the client\n@param {string} client.name - name of client\n@param {string} client.id - client id\n@param {string} client.tenant - Auth0 tenant name\n@param {object} client.metadata - client metadata\n@param {array|undefined} scope - array of strings representing the scope claim or undefined\n@param {string} audience - token's audience claim\n@param {object} context - additional authorization context\n@param {object} context.webtask - webtask context\n@param {function} cb - function (error, accessTokenClaims)\n*/\nmodule.exports = function(client, scope, audience, context, cb) {\n  var access_token = {};\n  access_token.scope = scope;\n\n  var addSystemRolesToUser = function (client, cb) {\n    var systemRoles = [\n      // Inserting generated list from role definitions here\n    ];\n\n    var systemRole = systemRoles.find(function (key) {\n      return key.client_name.toLowerCase() === client.name.toLowerCase();\n    });\n\n    if (systemRole) {\n      cb(null, systemRole.roles);\n    } else {\n      cb(null, []);\n    }\n  };\n\n  addSystemRolesToUser(client, function (err, roles) {\n    if (err) {\n      cb(err);\n    } else {\n      access_token.scope.push(roles);\n      cb(null, access_token);\n    }\n  });\n};\n\n"


def setup_hook_specs():
    return [HookDetail("forste_navn", "ForsteScript", False)]


def setup_hook_info_response_mock():
    return {
        "jti": "63db4a1c7e9a4b3da138fcb1aac009ff",
        "iat": 1504099716,
        "ca": [
            "e415a717fb8d44d998f7482daac5cfaf"
        ],
        "dd": 0,
        "ten": "ndla",
        "ectx": "Z5tqFmh49CqCks4rIKh+X5nKcTBzXT8IjrouqZ+3YAUiGHf5TJ0WG1RMNi+VA/BhyN1Igfo6DjowzWUIHvwSRaxcW2JcjR74Gu0xFk4vSM/2SLjAg6VuDmC+0oYCcnq8.8EDuBkBP5VhZNXrFKxFywg==",
        "jtn": "forste_navn",
        "pb": 2,
        "url": "webtask://localhost/api/data/code/ndla%2Fforste_navn",
        "code": "ForsteScript",
        "meta": {
            "wt-compiler": "auth0-ext-compilers/client-credentials-exchange",
            "auth0-extension": "runtime",
            "auth0-extension-name": "credentials-exchange",
            "auth0-extension-secret": "***REMOVED***",
        },
        "webtask_url": "https://ndla.eu.webtask.io/forste_navn"
    }


def setup_hook_names_response_mock():
    return [
        {
            "container": "ndla",
            "name": "ForsteNavn",
            "url": "https://ndla.eu.webtask.io/forste_navn",
            "meta": {
                "wt-compiler": "auth0-ext-compilers/client-credentials-exchange",
                "auth0-extension": "runtime",
                "auth0-extension-name": "credentials-exchange",
                "auth0-extension-secret": "***REMOVED***",
            }
        }
    ]


def setup_default_test_object():
    wt_mock = Mock()
    wt_mock.get_hook_info.return_value = setup_hook_info_response_mock()
    wt_mock.get_hook_names.return_value = setup_hook_names_response_mock()

    hooks = Hooks(wt_mock)
    hooks.hook_specs = setup_hook_specs()

    return hooks


class ValidateHookNameTest(unittest.TestCase):
    hooks = None

    def setup_method(self, method):
        self.hooks = Hooks(Mock())
        self.hooks.hook_specs = setup_hook_specs()

    def test_correct_name(self):
        # Tests that no exception is raised
        self.hooks._Hooks__validate_hook_name()

    def test_no_blanks(self):
        self.hooks.hook_specs[0].name = "forste navn"
        with pytest.raises(Exception):
            self.hooks._Hooks__validate_hook_name()

    def test_no_uppercase_letters(self):
        self.hooks.hook_specs[0].name = "ForsteNavn"
        with pytest.raises(Exception):
            self.hooks._Hooks__validate_hook_name()


class CreateKillListTest(unittest.TestCase):
    def setup_method(self, method):
        self.hooks = setup_default_test_object()

    def test_remove_spec_hook(self):
        self.hooks.hook_specs = []
        self.hooks._Hooks__get_registered_hooks()
        self.hooks._Hooks__create_kill_list()
        kill_list_names = [hook.get('jtn') for hook in self.hooks.kill_list]
        assert 'forste_navn' in kill_list_names


class HookCorrectTest(unittest.TestCase):
    def setup_method(self, method):
        self.hooks = setup_default_test_object()
        self.hooks.registered_hooks = []
        self.hooks._Hooks__get_registered_hooks()

    def test_normal_ok(self):
        assert self.hooks._Hooks__hook_correct(self.hooks.hook_specs[0], True)

    def test_missing_hook(self):
        self.hooks.registered_hooks = []
        assert not self.hooks._Hooks__hook_correct(self.hooks.hook_specs[0], True)

    def test_wrong_script(self):
        self.hooks.registered_hooks[0]['code'] = "Tullescript"
        assert not self.hooks._Hooks__hook_correct(self.hooks.hook_specs[0], True)

    def test_wt_compiler(self):
        self.hooks.registered_hooks[0]['meta']['wt-compiler'] = "Tullball"
        assert not self.hooks._Hooks__hook_correct(self.hooks.hook_specs[0], True)

    def test_auth0_extension(self):
        self.hooks.registered_hooks[0]['meta']['auth0-extension'] = "Tullball"
        assert not self.hooks._Hooks__hook_correct(self.hooks.hook_specs[0], True)

    def test_auth0_extension_name(self):
        self.hooks.registered_hooks[0]['meta']['auth0-extension-name'] = "Tullball"
        assert not self.hooks._Hooks__hook_correct(self.hooks.hook_specs[0], True)


class InsertRolesInHookTest(unittest.TestCase):
    hooks = None
    correct_script_first_part = "/**\n@param {object} client - information about the client\n@param {string} client.name - name of client\n@param {string} client.id - client id\n@param {string} client.tenant - Auth0 tenant name\n@param {object} client.metadata - client metadata\n@param {array|undefined} scope - array of strings representing the scope claim or undefined\n@param {string} audience - token's audience claim\n@param {object} context - additional authorization context\n@param {object} context.webtask - webtask context\n@param {function} cb - function (error, accessTokenClaims)\n*/\nmodule.exports = function(client, scope, audience, context, cb) {\n  var access_token = {};\n  access_token.scope = scope;\n\n  var addSystemRolesToUser = function (client, cb) {\n    var systemRoles = [\n      "
    correct_script_role_part = None
    correct_script_last_part = "    ];\n\n    var systemRole = systemRoles.find(function (key) {\n      return key.client_name.toLowerCase() === client.name.toLowerCase();\n    });\n\n    if (systemRole) {\n      cb(null, systemRole.roles);\n    } else {\n      cb(null, []);\n    }\n  };\n\n  addSystemRolesToUser(client, function (err, roles) {\n    if (err) {\n      cb(err);\n    } else {\n      access_token.scope.push(roles);\n      cb(null, access_token);\n    }\n  });\n};\n\n"
    correct_script = None

    def setup_method(self, method):
        self.hooks = Hooks(Mock())
        self.hooks.hook_specs = []
        self.hooks.role_specs = []
        self.hooks._Hooks__read_hooks_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        self.hooks._Hooks__read_roles_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        self.hooks._Hooks__read_available_environments_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        self.correct_script_role_part = "{client_name: 'content-import', roles: ['images-test:write', 'images-prod:write', 'images-staging:write']},\n      " \
                                        "{client_name: 'swagger', roles: ['listing-test:write', 'audio-test:write', 'images-test:write', 'articles-test:write']}\n"
        self.correct_script = self.correct_script_first_part + self.correct_script_role_part + self.correct_script_last_part

    def test_replace_info_in_script(self):
        self.hooks._Hooks__replace_info_in_script()
        assert self.correct_script == self.hooks.hook_specs[0].script

    def test_add_exploding_correct(self):
        self.hooks.role_specs[1].roles = ['listing:write']
        self.hooks._Hooks__replace_info_in_script()
        self.correct_script_role_part = "{client_name: 'content-import', roles: ['images-test:write', 'images-prod:write', 'images-staging:write']},\n      " \
                                        "{client_name: 'swagger', roles: ['listing-test:write', 'listing-staging:write', 'listing-prod:write']}\n"
        self.correct_script = self.correct_script_first_part + self.correct_script_role_part + self.correct_script_last_part
        assert self.correct_script == self.hooks.hook_specs[0].script

    def test_remove_exploding_correct(self):
        self.hooks.role_specs[0].roles = ['articles-test:publish']
        self.hooks._Hooks__replace_info_in_script()
        self.correct_script_role_part = "{client_name: 'content-import', roles: ['articles-test:publish']},\n      " \
                                        "{client_name: 'swagger', roles: ['listing-test:write', 'audio-test:write', 'images-test:write', 'articles-test:write']}\n"
        self.correct_script = self.correct_script_first_part + self.correct_script_role_part + self.correct_script_last_part
        assert self.correct_script == self.hooks.hook_specs[0].script


class ValidateRolesSpecificationTest(unittest.TestCase):
    hooks = None

    def setup_method(self, method):
        self.hooks = Hooks(Mock())
        self.hooks._Hooks__read_roles_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        self.hooks._Hooks__read_available_environments_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))

    def test_normal_ok(self):
        # Tests that noe exception is raised
        self.hooks._Hooks__validate_role_specs()

    def test_wrong_environment_suffix(self):
        self.hooks.role_specs[0].roles = ['images-tull:write']
        with pytest.raises(Exception):
            self.hooks._Hooks__validate_role_specs()

    def test_environment_suffix_ok(self):
        self.hooks.role_specs[0].roles = ['images-test:write']
        # Tests that noe exception is raised
        self.hooks._Hooks__validate_role_specs()

    def test_no_environment_suffix(self):
        self.hooks.role_specs[0].roles = ['images:write']
        # Tests that noe exception is raised
        self.hooks._Hooks__validate_role_specs()

    def test_missing_delimiter(self):
        self.hooks.role_specs[0].roles = ['tull']
        with pytest.raises(Exception):
            self.hooks._Hooks__validate_role_specs()

    def test_multiple_delimiters(self):
        self.hooks.role_specs[0].roles = ['tull1:tull2:tull3']
        with pytest.raises(Exception):
            self.hooks._Hooks__validate_role_specs()

    def test_multiple_env_delimiters(self):
        self.hooks.role_specs[0].roles = ['tull1-tull2-tull3:write']
        with pytest.raises(Exception):
            self.hooks._Hooks__validate_role_specs()

    def test_missing_role_name(self):
        self.hooks.role_specs[0].roles = ['tull1-test:']
        with pytest.raises(Exception):
            self.hooks._Hooks__validate_role_specs()

    def test_missing_client_name(self):
        self.hooks.role_specs[0].roles = [':tull']
        with pytest.raises(Exception):
            self.hooks._Hooks__validate_role_specs()
