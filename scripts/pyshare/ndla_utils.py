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
    local_docker_compose_file = os.path.join(settings.environments_path, settings.local_environment, settings.all_compose_filename)
    components_config = yaml.load(file(local_docker_compose_file, "r"))

    return components_config["services"].keys()


def get_component_in_current_dir():
    curdir = os.getcwd()
    containingdir = os.path.dirname(curdir)
    component = os.path.relpath(curdir, containingdir)
    return "ndla/{}".format(component)


def run_local(command, env_vars=None):
    if not env_vars:
        env_vars = {}

    with shell_env(**env_vars):
        output = fabric.api.local(command, capture=True)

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
