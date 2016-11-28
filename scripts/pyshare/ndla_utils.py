import fabric.api
import os
import random
import string
import yaml
from fabric.context_managers import shell_env
from termcolor import colored

import ndla_settings as settings


def get_bind_port(component, environment):
    environment_dir = os.path.join(settings.environments_path, environment)

    if environment == settings.local_environment:
        with open(os.path.join(environment_dir, "all.yml"), 'r') as stream:
            yamlcontent = yaml.load(stream)
            return yamlcontent["services"][component.replace("ndla/", "")]["ports"][0].split(":")[0]

    with open(os.path.join(environment_dir, component + ".yml"), 'r') as stream:
        yamlcontent = yaml.load(stream)
        return yamlcontent[component.replace("ndla/", "")]["ports"][0].split(":")[0]


def component_has_env_variable(component, environment, variable):
    environment_dir = os.path.join(settings.environments_path, environment)

    if environment == settings.local_environment:
        with open(os.path.join(environment_dir, "all.yml"), 'r') as stream:
            yamlcontent = yaml.load(stream)
            env_variables = yamlcontent.get("services").get(component.replace("ndla/", ""), {}).get("environment", {})
            return len(filter(lambda x: x.startswith(variable), env_variables)) > 0

    with open(os.path.join(environment_dir, component + ".yml"), 'r') as stream:
        yamlcontent = yaml.load(stream)
        env_variables = yamlcontent.get(component.replace("ndla/", ""), {}).get("environment", {})
        return len(filter(lambda x: x.startswith(variable), env_variables)) > 0


def autocomplete(args, available_values):
    if len(args) > len(available_values):
        return []
    else:
        return available_values[len(args)]


def env_folders():
    return [name for name in os.listdir(settings.environments_path) if not name == 'config' and
            os.path.isdir(os.path.join(settings.environments_path, name))]


def get_all_local_components():
    def add_ndla_prefix_if_ndla_component(component_name):
        if component_name in ["postgres", "search-engine"]:
            return component_name
        return "ndla/%s" % component_name

    local_docker_compose_file = os.path.join(settings.environments_path, settings.local_environment, settings.all_compose_filename)
    components_config = yaml.load(file(local_docker_compose_file, "r"))

    component_names = components_config["services"].keys()
    return map(add_ndla_prefix_if_ndla_component, component_names)


def get_component_in_current_dir():
    curdir = os.getcwd()
    containingdir = os.path.dirname(curdir)
    component = os.path.relpath(curdir, containingdir)
    return "ndla/{}".format(component)


def get_host_address(component_info):
    remote_command = "ip -4 -o addr show eth0 | awk '{print $4}' | cut -d'/' -f1"

    if component_info.is_local_env():
        return "localhost"

    return api_run(component_info, remote_command)


def api_run(component_info, command, env_vars=None):
    if not env_vars:
        env_vars = {}

    if component_info.environment == "local":
        with shell_env(**env_vars):
            output = fabric.api.local(command, capture=True)
    else:
        with fabric.api.settings(use_ssh_config=True, host_string=component_info.user_at_host), \
             fabric.api.hide('running', 'output'), shell_env(**env_vars):
            output = fabric.api.run(command)

    print output
    return output


def password_with_length(length):
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(length))


def fail_with_message(message):
    print colored(">>> " + message, "red")
    exit(1)


def error_message(message):
    print colored(">>> " + message, "red")


def milestone_message(message):
    print colored(">>> " + message, "green")


def warning_message(message):
    print colored(">>> " + message, "yellow")


def log_message(message):
    print ">>> " + message


class cd:
    def __init__(self, path):
        self.path = os.path.expanduser(path)

    def __exit__(self, etype, value, traceback):
        os.chdir(self.old_path)

    def __enter__(self):
        self.old_path = os.getcwd()
        os.chdir(self.path)
