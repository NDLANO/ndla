import json
import re

import yaml

from .. import ndla_settings as settings
from ..ndla_utils import warning_message, info_message, milestone_message


class RuleDetail:
    def __init__(self, name, order, script, script_override_roles):
        self.name = name
        self.script = script
        self.order = order
        self.script_override_roles = script_override_roles

    def __repr__(self):
        return "{}, {}, {}, {}".format(self.name, self.order, self.script_override_roles, self.script)


class UserRoleDetail:
    def __init__(self, roles, emails):
        self.roles = roles
        self.emails = emails

    def __repr__(self):
        return "{}, {}".format(self.roles, self.emails)


class Rules:
    rules_url = "api/v2/rules"
    auth0 = None
    rule_specs = []
    role_specs = []
    registered_rules = []
    kill_list = []
    available_environments = []

    def __init__(self, auth0):
        self.auth0 = auth0

    def config(self, dry_run, verbose):
        self.__read_rules_from_spec(settings.auth0_config_file)
        self.__read_roles_from_spec(settings.auth0_config_file)
        self.__read_available_environments_from_spec(settings.auth0_config_file)
        self.__validate_order_of_rule_specs()
        self.__validate_role_specs()
        self.__replace_info_in_script()
        self.__get_registered_rules()
        self.__create_kill_list()

        for unwanted_rule in self.kill_list:
            warning_message("Deleting rule '{}'".format(unwanted_rule.get('name')))
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                self.auth0.delete("{}/{}".format(self.rules_url, unwanted_rule.get('id')))

        self.__get_registered_rules()

        for rule in self.rule_specs:
            if not self.__rule_correct(rule, verbose):
                milestone_message("Rule '{}' is misconfigured. Reconfiguring it.".format(rule.name))
                if dry_run:
                    info_message("--- Dry run, not doing anything ---")
                else:
                    if self.__corresponding_registered_rule(rule):
                        self.auth0.delete("{}/{}".format(self.rules_url, self.__corresponding_registered_rule(rule).get('id')))
                    self.__create_rule(rule)

    def __get_registered_rules(self):
        response = self.auth0.get("{}".format(self.rules_url))
        if not response.status_code == 200:
            raise Exception("Error getting registered rules. Received status {} and response {}".format(response.status_code, response.json()))
        self.registered_rules = response.json()

    def __read_roles_from_spec(self, file):
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["personal_roles"]:
                roles = dict(yml["personal_roles"])
                for key in list(roles.keys()):
                    item = roles[key]
                    user_roles = item.get("roles")
                    users = item.get("emails")
                    self.role_specs.append(UserRoleDetail(user_roles, users))

    def __read_rules_from_spec(self, file):
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["rules"]:
                rules = dict(yml["rules"])
                for rule_no in list(rules.keys()):
                    item = rules[rule_no]
                    name = item.get("name")
                    script = item.get("script")
                    script_override_roles = item.get("script_override_roles")

                    self.rule_specs.append(RuleDetail(name, rule_no, script, script_override_roles))

    def __read_available_environments_from_spec(self, file):
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["available_environments"]:
                self.available_environments = yml["available_environments"]

    def __replace_info_in_script(self):
        rules = [rule for rule in self.rule_specs if rule.script_override_roles]
        for rule in rules:
            user_structure = dict()
            for role_spec in self.role_specs:
                for email in role_spec.emails:
                    user_roles = user_structure.get(email)
                    if not user_roles:
                        user_roles = []
                    for role_spec_role in self.__explode_roles(role_spec.roles):
                        user_roles.append(role_spec_role)
                    user_structure[email] = list(set(user_roles))

            role_list = []
            for user in list(user_structure.keys()):
                role_list.append("{email: '" + user + "', roles: " + str(user_structure[user]) + "}")

            rule.script = rule.script.replace("// Inserting generated list from role definitions here", ',\n      '.join(role_list))

    def __explode_roles(self, roles):
        exploded_roles = []
        for role in roles:
            env_separator_match = re.search('.*-.*', role)
            if env_separator_match:
                exploded_roles.append(role)
            else:
                role_match = re.search('(.+?):(.+?)$', role)
                for available_env in self.available_environments:
                    exploded_roles.append(role_match.group(1) + "-" + available_env + ":" + role_match.group(2))
        return exploded_roles

    def __validate_order_of_rule_specs(self):
        orders = sorted([rule.order for rule in self.rule_specs])
        if not len(orders) == len(set(orders)):
            raise Exception("List of rules includes duplicates. ({})".format(orders))
        if not orders[0] == 1:
            raise Exception("First rule has to have no 1. ({})".format(orders))
        if not orders[-1] == len(orders):
            raise Exception("Rules have to be ordered strictly increasing. ({})".format(orders))

    def __validate_role_specs(self):
        for role_spec in self.role_specs:
            for role in role_spec.roles:
                if not role.count(':') == 1:
                    raise Exception("Misconfigured role_specification: {}. Role value should only have one ':'".format(role_spec))
                if role.count('-') > 1:
                    raise Exception("Misconfigured role_specification: {}. Role value should have at most one '-'".format(role_spec))
                if role.index(':') == 0:
                    raise Exception("Misconfigured role_specification: {}. Role value must have a client name before ':'".format(role_spec))
                if role.index(':') == len(role) - 1:
                    raise Exception("Misconfigured role_specification: {}. Role value must have a role name after ':'".format(role_spec))
                env_match = re.search('.*-(.+):.*', role)
                if env_match:
                    env = env_match.group(1)
                    if not env in self.available_environments:
                        raise Exception("Found unknown environment {} in role_specification: {}".format(env, role_spec))

    def __create_kill_list(self):
        rules_spec_names = [rule.name for rule in self.rule_specs]
        deletable_rules = [rule for rule in self.registered_rules if not rule.get('name') in rules_spec_names]
        self.kill_list = deletable_rules

    def __rule_correct(self, rule, verbose=False):
        registered_rule = self.__corresponding_registered_rule(rule)
        if not registered_rule:
            return False

        order_matches = registered_rule.get("order") == rule.order
        script_matches = registered_rule.get("script") == rule.script

        all_match = order_matches and script_matches

        if verbose and not all_match:
            if not order_matches:
                self.__print_discrepancy("Order", rule.order, registered_rule.get("order"))
            if not script_matches:
                self.__print_discrepancy("Script", rule.script, registered_rule.get("script"))

        return all_match

    def __print_discrepancy(self, value, specified, registered):
        print(("{} misconfigured.\nRegistered value: \n{}\nSpecified value: \n{}".format(value, registered, specified)))

    def __corresponding_registered_rule(self, rule):
        registered_rule = [reg_rule for reg_rule in self.registered_rules if reg_rule.get("name") == rule.name]
        if not registered_rule:
            return None
        else:
            return registered_rule[0]

    def __create_rule(self, rule):
        response = self.auth0.post("{}".format(self.rules_url), {
            "name": rule.name,
            "script": rule.script,
            "order": rule.order,
            "enabled": True
        })
        if not response.status_code == 201:
            raise Exception("Error creating rule '{}'. Received status {} and response {}".format(
                rule.name, response.status_code, response.json()))

    def print_config(self):
        rules_response = self.auth0.get(self.rules_url).json()
        print()
        print("Rules:")
        print(json.dumps(rules_response))
