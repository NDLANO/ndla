import json
import re

from ruamel import yaml
import sys
import pprint

from .. import ndla_settings as settings
from ..ndla_utils import warning_message, info_message, milestone_message, unified_diff, bool_diff


class RuleDetail:
    def __init__(self, name, order, script, script_override_roles, enabled):
        self.name = name
        self.script = script
        self.order = order
        self.script_override_roles = script_override_roles
        self.enabled = enabled

    def __repr__(self):
        return "{}, {}, {}, {}".format(self.name, self.order, self.script_override_roles, self.script)


class UserRoleDetail:
    def __init__(self, roles, emails):
        self.roles = roles
        self.emails = emails

    def __repr__(self):
        return "UserRoleDetail({}, {})".format(self.roles, self.emails)


class Rules:
    auth0 = None
    rule_specs = []
    role_specs = []
    registered_rules = []
    kill_list = []
    available_environments = []

    def __init__(self, env, auth0):
        self.env = env
        self.auth0 = auth0

    def config(self, dry_run, verbose):
        self.rule_specs = self.__read_rules_from_spec(settings.auth0_config_file)
        self.role_specs = self.__read_roles_from_spec(self.env, settings.auth0_config_file)
        self.available_environments = self.__read_available_environments_from_spec(settings.auth0_config_file)
        self.__validate_order_of_rule_specs()
        self.__validate_role_specs()
        self.__replace_info_in_script()
        self.registered_rules = self.__get_registered_rules()
        self.kill_list = self.__create_kill_list()

        for unwanted_rule in self.kill_list:
            warning_message("Deleting rule '{}'".format(unwanted_rule.get('name')))
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                self.auth0.rules.delete(unwanted_rule.get('id'))

        self.registered_rules = self.__get_registered_rules()

        for rule in self.rule_specs:
            if not self.__rule_correct(rule, verbose):
                milestone_message("Rule '{}' is misconfigured. Reconfiguring it.".format(rule.name))
                if dry_run:
                    info_message("--- Dry run, not doing anything ---")
                else:
                    if self.__corresponding_registered_rule(rule):
                        self.auth0.rules.delete(self.__corresponding_registered_rule(rule).get('id'))
                    self.__create_rule(rule)

    def __get_registered_rules(self):
        return self.auth0.rules.get_all()

    def __read_roles_from_spec(self, env, file):
        roles_spec = []
        with open(file, 'r') as stream:
            yml = yaml.safe_load(stream)
            if yml and yml["personal_roles"]:
                roles = dict(yml["personal_roles"]["roles"])
                for key in list(roles.keys()):
                    item = roles[key]
                    permissions = item.get("permissions", {}).get(env)
                    if permissions:
                        users = item.get("emails")
                        roles_spec.append(UserRoleDetail(permissions, users))
        return roles_spec

    def __read_rules_from_spec(self, file):
        rules_spec = []
        with open(file, 'r') as stream:
            yml = yaml.safe_load(stream)
            if yml and yml["rules"]:
                rules = dict(yml["rules"])
                for rule_no in list(rules.keys()):
                    item = rules[rule_no]
                    name = item.get("name")
                    script = item.get("script")
                    script_override_roles = item.get("script_override_roles")
                    enabled = item.get("enabled", True)

                    rules_spec.append(RuleDetail(name, rule_no, script, script_override_roles, enabled))
        return rules_spec

    def __read_available_environments_from_spec(self, file):
        available_envs = []
        with open(file, 'r') as stream:
            yml = yaml.safe_load(stream)
            if yml and yml["available_environments"]:
                available_envs = yml["available_environments"]
        return available_envs

    def __replace_info_in_script(self):
        rules = [rule for rule in self.rule_specs if rule.script_override_roles]
        for rule in rules:
            user_structure = dict()
            for role_spec in self.role_specs:
                for email in role_spec.emails:
                    user_roles = user_structure.get(email, [])
                    user_roles += role_spec.roles
                    user_structure[email] = sorted(list(set(user_roles)))

            role_list = []

            for user in sorted(list(user_structure.keys())):
                role_list.append("{email: '%s', roles: %s}" % (user, str(user_structure[user])))

            rule.script = rule.script.replace("// Inserting generated list from role definitions here",
                                              ',\n      '.join(role_list))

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
                    raise Exception(
                        "Misconfigured role_specification: {}. Role value should only have one ':'".format(role_spec))
                if role.count('-') > 1:
                    raise Exception(
                        "Misconfigured role_specification: {}. Role value should have at most one '-'".format(
                            role_spec))
                if role.index(':') == 0:
                    raise Exception(
                        "Misconfigured role_specification: {}. Role value must have a client name before ':'".format(
                            role_spec))
                if role.index(':') == len(role) - 1:
                    raise Exception(
                        "Misconfigured role_specification: {}. Role value must have a role name after ':'".format(
                            role_spec))
                env_match = re.search('.*-(.+):.*', role)
                if env_match:
                    env = env_match.group(1)
                    if not env in self.available_environments:
                        raise Exception("Found unknown environment {} in role_specification: {}".format(env, role_spec))

    def __create_kill_list(self):
        rules_spec_names = [rule.name for rule in self.rule_specs]
        return [rule for rule in self.registered_rules if not rule.get('name') in rules_spec_names]

    def __rule_correct(self, rule, verbose):
        registered_rule = self.__corresponding_registered_rule(rule)
        if not registered_rule:
            return False

        order_matches = registered_rule.get("order") == rule.order
        script_matches = registered_rule.get("script") == rule.script
        enabled_matches = registered_rule.get("enabled") == rule.enabled

        all_match = order_matches and script_matches and enabled_matches

        if verbose and not all_match:
            if not order_matches:
                self.__print_discrepancy("Order", rule.order, registered_rule.get("order"), verbose)
            if not script_matches:
                self.__print_discrepancy("Script", rule.script, registered_rule.get("script"), verbose)
            if not enabled_matches:
                self.__print_discrepancy("Enabled", rule.enabled, registered_rule.get("enabled"), verbose)

        return all_match

    def __print_discrepancy(self, value, specified, registered, verbose):
        print("{} misconfigured.".format(value))

        if verbose > 1:
            print(("Registered value: \n{}\nSpecified value: \n{}".format(registered, specified)))
        elif verbose > 0:
            print("Registered / Specified diff:")
            if type(registered) == bool and type(specified) == bool:
                bd = bool_diff(value, registered, specified)
                print(bd)
            else:
                d = unified_diff(registered.splitlines(keepends=True), specified.splitlines(keepends=True), value)
                sys.stdout.writelines(d)
            print()

    def __corresponding_registered_rule(self, rule):
        registered_rule = [reg_rule for reg_rule in self.registered_rules if reg_rule.get("name") == rule.name]
        if not registered_rule:
            return None
        else:
            return registered_rule[0]

    def __create_rule(self, rule):
        self.auth0.rules.create(rule.name, rule.script, rule.order, rule.enabled)

    def print_config(self):
        rules_response = self.auth0.rules.get_all()
        print()
        print("Rules:")
        print(json.dumps(rules_response))
