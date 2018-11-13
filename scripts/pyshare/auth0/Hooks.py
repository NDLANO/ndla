import json

import re
import yaml

from .. import ndla_settings as settings
from ..ndla_utils import warning_message, info_message, milestone_message


class HookDetail:
    def __init__(self, name, script, script_override_roles):
        self.name = name
        self.script = script
        self.script_override_roles = script_override_roles
        self.wt_compiler = "auth0-ext-compilers/client-credentials-exchange"
        self.auth0_extension = "runtime"
        self.auth0_extension_name = "credentials-exchange"

    def __str__(self):
        return "{}, {}, {}, {}, {}, {}".format(self.name, self.script_override_roles, self.script, self.wt_compiler, self.auth0_extension, self.auth0_extension_name)


class ClientRoleDetail:
    def __init__(self, roles, client_names):
        self.roles = roles
        self.client_names = client_names

    def __str__(self):
        return "{}, {}".format(self.roles, self.client_names)


class Hooks:
    wt = None
    hook_specs = []
    role_specs = []
    registered_hooks = []
    kill_list = []

    def __init__(self, wt):
        self.wt = wt

    def config(self, dry_run, verbose):
        self.__read_hooks_from_spec(settings.auth0_config_file)
        self.__read_roles_from_spec(settings.auth0_config_file)
        self.__read_available_environments_from_spec(settings.auth0_config_file)
        self.__validate_hook_name()
        self.__validate_client_names(settings.auth0_config_file)
        self.__validate_role_specs()
        self.__replace_info_in_script()
        self.__get_registered_hooks()
        self.__create_kill_list()

        for unwanted_hook in self.kill_list:
            warning_message("Deleting hook '{}'".format(unwanted_hook.get('jtn')))
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                self.wt.remove_hook(unwanted_hook.get('jtn'))

        self.__get_registered_hooks()

        for hook in self.hook_specs:
            if not self.__hook_correct(hook, verbose):
                milestone_message("Hook '{}' is misconfigured. Reconfiguring it.".format(hook.name))
                if dry_run:
                    info_message("--- Dry run, not doing anything ---")
                else:
                    if self.__corresponding_registered_hook(hook):
                        self.wt.remove_hook(hook.name)
                    self.__create_hook(hook)

    def __get_registered_hooks(self):
        self.registered_hooks = []
        hook_names = self.wt.get_hook_names()
        for hook_name in hook_names:
            self.registered_hooks.append(self.wt.get_hook_info(hook_name))

    def __read_roles_from_spec(self, file):
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["system_roles"]:
                roles = dict(yml["system_roles"])
                for key in list(roles.keys()):
                    item = roles[key]
                    client_roles = item.get("roles")
                    clients = item.get("client_names")
                    self.role_specs.append(ClientRoleDetail(client_roles, clients))

    def __read_hooks_from_spec(self, file):
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["hook"]:
                item = dict(yml["hook"])
                name = item.get("name")
                script = item.get("script")
                script_override_roles = item.get("script_override_roles")

                self.hook_specs.append(HookDetail(name, script, script_override_roles))

    def __read_available_environments_from_spec(self, file):
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["available_environments"]:
                self.available_environments = yml["available_environments"]

    def __validate_hook_name(self):
        for hook in self.hook_specs:
            if ' ' in hook.name:
                raise Exception("Hook name is not allowed to contain blanks. ({})".format(hook.name))
            if not hook.name.islower():
                raise Exception("Hook name must only contain lowercase letters. ({})".format(hook.name))

    def __validate_client_names(self, file):
        specified_client_names = self.__get_client_names_from_spec(file)
        for role_spec in self.role_specs:
            for client_name in role_spec.client_names:
                if client_name not in specified_client_names:
                    raise Exception("Client name {} in system_role is not among the specified clients. (Specified client names {})".format(client_name, specified_client_names))

    def __get_client_names_from_spec(self, file):
        names = []
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["clients"]:
                clients = dict(yml["clients"])
                for client_name in list(clients.keys()):
                    item = clients[client_name]
                    names.append(item.get("name"))
        return names

    def __replace_info_in_script(self):
        hooks = [hook for hook in self.hook_specs if hook.script_override_roles]
        for hook in hooks:
            client_structure = dict()
            for role_spec in self.role_specs:
                for client_name in role_spec.client_names:
                    client_roles = client_structure.get(client_name)
                    if not client_roles:
                        client_roles = []
                    for role_spec_role in self.__explode_roles(role_spec.roles):
                        client_roles.append(role_spec_role)
                    client_structure[client_name] = list(set(client_roles))

            role_list = []
            for client_name in list(client_structure.keys()):
                role_list.append("{client_name: '" + client_name + "', roles: " + str(client_structure[client_name]) + "}")

            hook.script = hook.script.replace("// Inserting generated list from role definitions here", ',\n      '.join(role_list))

    def __explode_roles(self, roles):
        exploded_roles = []
        if roles is not None:
            for role in roles:
                env_separator_match = re.search('.*-.*', role)
                if env_separator_match:
                    exploded_roles.append(role)
                else:
                    role_match = re.search('(.+?):(.+?)$', role)
                    for available_env in self.available_environments:
                        exploded_roles.append(role_match.group(1) + "-" + available_env + ":" + role_match.group(2))
        return exploded_roles

    def __validate_role_specs(self):
        for role_spec in self.role_specs:
            if role_spec.roles is not None:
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
        hook_spec_names = [hook.name for hook in self.hook_specs]
        deletable_hooks = [hook for hook in self.registered_hooks if not hook.get('name') in hook_spec_names]
        self.kill_list = deletable_hooks

    def __hook_correct(self, hook, verbose=False):
        registered_hook = self.__corresponding_registered_hook(hook)
        if not registered_hook:
            return False

        script_matches = registered_hook.get("code") == hook.script
        wt_compiler_matches = registered_hook.get("meta").get("wt-compiler") == hook.wt_compiler
        auth0_extension_matches = registered_hook.get("meta").get("auth0-extension") == hook.auth0_extension
        auth0_extension_name_matches = registered_hook.get("meta").get("auth0-extension-name") == hook.auth0_extension_name
        auth0_extension_disabled_matches = "auth0-extension-disabled" not in registered_hook.get("meta")

        all_match = script_matches and wt_compiler_matches and auth0_extension_matches and auth0_extension_name_matches and auth0_extension_disabled_matches

        if verbose and not all_match:
            if not script_matches:
                self.__print_discrepancy("Script", hook.script, registered_hook.get("code"))
            if not wt_compiler_matches:
                self.__print_discrepancy("Wt-compiler", hook.wt_compiler, registered_hook.get("meta").get("wt-compiler"))
            if not auth0_extension_matches:
                self.__print_discrepancy("Auth0-extension", hook.auth0_extension, registered_hook.get("meta").get("auth0-extension"))
            if not auth0_extension_name_matches:
                self.__print_discrepancy("Auth0-extension-name", hook.auth0_extension_name, registered_hook.get("meta").get("auth0-extension-name"))
            if not auth0_extension_disabled_matches:
                self.__print_discrepancy("Auth0-extension-disabled", "UNDEFINED", registered_hook.get("meta").get("auth0-extension-disabled"))

        return all_match

    def __print_discrepancy(self, value, specified, registered):
        print(("{} misconfigured.\nRegistered value: \n{}\nSpecified value: \n{}".format(value, registered, specified)))

    def __corresponding_registered_hook(self, hook):
        registered_hook = [reg_hook for reg_hook in self.registered_hooks if reg_hook.get("jtn") == hook.name]
        if not registered_hook:
            return None
        else:
            return registered_hook[0]

    def __create_hook(self, hook):
        self.wt.create_hook(hook.name, hook.script, hook.wt_compiler, hook.auth0_extension, hook.auth0_extension_name)

        self.__get_registered_hooks()
        if not self.__hook_correct(hook, True):
            raise Exception("Error creating hook '{}'. See discrepancies in output above".format(hook.name))

    def print_config(self):
        hook_names = self.wt.get_hook_names()
        print()
        for hook_name in hook_names:
            print("Hook name: " + hook_name)
            print(json.dumps(self.wt.get_hook_info(hook_name)))
