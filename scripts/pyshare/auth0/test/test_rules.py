import os
import unittest

import pytest
from mock import Mock

from ..Rules import Rules, RuleDetail
from ....pyshare import ndla_settings as settings


class ReadRulesFromSpecTest(unittest.TestCase):
    rules = None

    def setup_method(self, method):
        self.rules = Rules(Mock())

    def test_read_rules_from_spec(self):
        self.rules._Rules__read_rules_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        specs = self.rules.rule_specs
        assert len(specs) == 2
        assert specs[0].name == "Test rule 1"
        assert specs[0].order == 1
        assert specs[
                   0].script == "function (user, context, callback) {\n  user.app_metadata = user.app_metadata || {};\n  user.app_metadata.ndla_id = user.app_metadata.ndla_id || require('uid-safe').sync(18);\n\n  auth0.users.updateAppMetadata(user.user_id, user.app_metadata)\n    .then(function(){\n        callback(null, user, context);\n    })\n    .catch(function(err){\n        callback(err);\n    });\n}\n\n"


def setup_rule_specs():
    return [RuleDetail("ForsteNavn", 1, "ForsteScript", None), RuleDetail("AndreNavn", 2, "AndreScript", None), RuleDetail("TredjeNavn", 3, "TredjeScript", None)]


def setup_response_mock():
    response_mock = Mock()
    response_mock.status_code = 200
    response_mock.json.return_value = [
        {
            "name": "ForsteNavn",
            "script": "ForsteScript",
            "enabled": True,
            "id": "ForsteId",
            "order": 1,
            "stage": "login_success"
        },
        {
            "name": "AndreNavn",
            "script": "AndreScript",
            "enabled": True,
            "id": "AndreId",
            "order": 2,
            "stage": "login_success"
        },
        {
            "name": "TredjeNavn",
            "script": "TredjeScript",
            "enabled": True,
            "id": "TredjeId",
            "order": 3,
            "stage": "login_success"
        }
    ]
    return response_mock


def setup_default_test_object():
    response_mock = setup_response_mock()
    auth0_mock = Mock()
    auth0_mock.get.return_value = response_mock

    rules = Rules(auth0_mock)
    rules.rule_specs = setup_rule_specs()

    return rules


class ValidateOrderOfRuleSpecsTest(unittest.TestCase):
    rules = None

    def setup_method(self, method):
        self.rules = Rules(Mock())
        self.rules.rule_specs = setup_rule_specs()

    def test_correct_orders(self):
        # Tests that noe exception is raised
        self.rules._Rules__validate_order_of_rule_specs()

    def test_duplicate_orders(self):
        self.rules.rule_specs[0].order = 1
        self.rules.rule_specs[1].order = 2
        self.rules.rule_specs[2].order = 2
        with pytest.raises(Exception):
            self.rules._Rules__validate_order_of_rule_specs()

    def test_orders_not_starting_with_one(self):
        self.rules.rule_specs[0].order = 2
        self.rules.rule_specs[1].order = 3
        self.rules.rule_specs[2].order = 4
        with pytest.raises(Exception):
            self.rules._Rules__validate_order_of_rule_specs()

    def test_orders_missing_number(self):
        self.rules.rule_specs[0].order = 1
        self.rules.rule_specs[1].order = 3
        self.rules.rule_specs[2].order = 4
        with pytest.raises(Exception):
            self.rules._Rules__validate_order_of_rule_specs()


class CreateKillListTest(unittest.TestCase):
    def setup_method(self, method):
        self.rules = setup_default_test_object()

    def test_remove_spec_rule(self):
        del self.rules.rule_specs[-1]
        self.rules._Rules__get_registered_rules()
        self.rules._Rules__create_kill_list()
        kill_list_names = [rule.get('name') for rule in self.rules.kill_list]
        assert 'TredjeNavn' in kill_list_names
        assert not 'AndreNavn' in kill_list_names


class RuleCorrectTest(unittest.TestCase):
    def setup_method(self, method):
        self.rules = setup_default_test_object()
        self.rules._Rules__get_registered_rules()

    def test_normal_ok(self):
        assert self.rules._Rules__rule_correct(self.rules.rule_specs[0], True)

    def test_missing_rule(self):
        self.rules.registered_rules = []
        assert not self.rules._Rules__rule_correct(self.rules.rule_specs[0], True)

    def test_wrong_order(self):
        self.rules.registered_rules[0]['order'] = 5
        assert not self.rules._Rules__rule_correct(self.rules.rule_specs[0], True)

    def test_wrong_script(self):
        self.rules.registered_rules[0]['script'] = "Tullescript"
        assert not self.rules._Rules__rule_correct(self.rules.rule_specs[0], True)


class InsertRolesInRuleTest(unittest.TestCase):
    rules = None
    correct_script_first_part = "function (user, context, callback) {\n  user.app_metadata = user.app_metadata || {};\n\n  var addRolesToUser = function (user, cb) {\n    var userRoles = [\n      "
    correct_script_role_part = None
    correct_script_last_part = "    ]\n\n    var userRole = userRoles.find(function (key) {\n      return key.email.toLowerCase() === user.email.toLowerCase()\n    })\n\n    if (userRole) {\n      cb(null, userRole.roles);\n    } else {\n      cb(null, []);\n    }\n  };\n\n  addRolesToUser(user, function (err, roles) {\n    if (err) {\n      callback(err);\n    } else {\n      user.app_metadata.roles = roles;\n      auth0.users.updateAppMetadata(user.user_id, user.app_metadata)\n        .then(function () {\n          callback(null, user, context);\n        })\n        .catch(function (err) {\n          callback(err);\n        });\n    }\n  });\n}\n\n"
    correct_script = None

    def setup_method(self, method):
        self.rules = Rules(Mock())
        self.rules.rule_specs = []
        self.rules.role_specs = []
        self.rules._Rules__read_rules_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        self.rules._Rules__read_roles_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        self.rules._Rules__read_available_environments_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        self.correct_script_role_part = "{email: '***REMOVED***', roles: ['articles-staging:publish', 'articles-test:publish', 'articles-prod:publish']},\n      " \
                                        "{email: '***REMOVED***', roles: ['articles-staging:write', 'articles-staging:publish', 'articles-test:publish', 'images-staging:write', 'articles-prod:publish']},\n      " \
                                        "{email: '***REMOVED***', roles: ['articles-staging:write', 'images-staging:write']}\n"
        self.correct_script = self.correct_script_first_part + self.correct_script_role_part + self.correct_script_last_part

    def test_replace_info_in_script(self):
        self.rules._Rules__replace_info_in_script()
        assert self.correct_script == self.rules.rule_specs[1].script

    def test_add_exploding_correct(self):
        self.rules.role_specs[1].roles = ['images:write']
        self.rules._Rules__replace_info_in_script()
        self.correct_script_role_part = "{email: '***REMOVED***', roles: ['articles-staging:publish', 'articles-test:publish', 'articles-prod:publish']},\n      " \
                                        "{email: '***REMOVED***', roles: ['articles-test:publish', 'images-prod:write', 'articles-staging:publish', 'images-staging:write', 'images-test:write', 'articles-prod:publish']},\n      " \
                                        "{email: '***REMOVED***', roles: ['images-test:write', 'images-prod:write', 'images-staging:write']}\n"
        self.correct_script = self.correct_script_first_part + self.correct_script_role_part + self.correct_script_last_part
        assert self.correct_script == self.rules.rule_specs[1].script

    def test_remove_exploding_correct(self):
        self.rules.role_specs[0].roles = ['articles-test:publish']
        self.rules._Rules__replace_info_in_script()
        self.correct_script_role_part = "{email: '***REMOVED***', roles: ['articles-test:publish']},\n      " \
                                        "{email: '***REMOVED***', roles: ['articles-staging:write', 'articles-test:publish', 'images-staging:write']},\n      " \
                                        "{email: '***REMOVED***', roles: ['articles-staging:write', 'images-staging:write']}\n"
        self.correct_script = self.correct_script_first_part + self.correct_script_role_part + self.correct_script_last_part
        assert self.correct_script == self.rules.rule_specs[1].script


class ValidateRolesSpecificationTest(unittest.TestCase):
    rules = None

    def setup_method(self, method):
        self.rules = Rules(Mock())
        self.rules._Rules__read_roles_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        self.rules._Rules__read_available_environments_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))

    def test_normal_ok(self):
        # Tests that noe exception is raised
        self.rules._Rules__validate_role_specs()

    def test_wrong_environment_suffix(self):
        self.rules.role_specs[0].roles = ['images-tull:write']
        with pytest.raises(Exception):
            self.rules._Rules__validate_role_specs()

    def test_environment_suffix_ok(self):
        self.rules.role_specs[0].roles = ['images-test:write']
        # Tests that noe exception is raised
        self.rules._Rules__validate_role_specs()

    def test_no_environment_suffix(self):
        self.rules.role_specs[0].roles = ['images:write']
        # Tests that noe exception is raised
        self.rules._Rules__validate_role_specs()

    def test_missing_delimiter(self):
        self.rules.role_specs[0].roles = ['tull']
        with pytest.raises(Exception):
            self.rules._Rules__validate_role_specs()

    def test_multiple_delimiters(self):
        self.rules.role_specs[0].roles = ['tull1:tull2:tull3']
        with pytest.raises(Exception):
            self.rules._Rules__validate_role_specs()

    def test_multiple_env_delimiters(self):
        self.rules.role_specs[0].roles = ['tull1-tull2-tull3:write']
        with pytest.raises(Exception):
            self.rules._Rules__validate_role_specs()

    def test_missing_role_name(self):
        self.rules.role_specs[0].roles = ['tull1-test:']
        with pytest.raises(Exception):
            self.rules._Rules__validate_role_specs()

    def test_missing_client_name(self):
        self.rules.role_specs[0].roles = [':tull']
        with pytest.raises(Exception):
            self.rules._Rules__validate_role_specs()
