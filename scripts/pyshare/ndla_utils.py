import fabric.api
import os
import random
import string
import yaml
from fabric.context_managers import shell_env
from termcolor import colored

import ndla_settings as settings
from ssh_utils import NDLASSHTunnel


def get_local_bind_port(component):
    with open(settings.local_docker_config_file, 'r') as stream:
        yamlcontent = yaml.load(stream)
        return yamlcontent["services"][component.component_name]["ports"][0].split(":")[0]


def autocomplete(args, available_values):
    if len(args) > len(available_values):
        return []
    else:
        return available_values[len(args)]


def env_folders():
    return [name for name in os.listdir(settings.environments_path) if not name == 'config' and
            os.path.isdir(os.path.join(settings.environments_path, name))]


def component_environment_path(environment):
    return os.path.join(settings.environments_path, environment)


def get_all_local_components():
    components_config = yaml.load(file(settings.local_docker_config_file, "r"))
    return components_config["services"].keys()


def get_all_aws_components():
    return [name.partition(".")[0] for name in os.listdir(settings.remote_docker_config_folder) if
            not name in ['standard-component.yml', 'migration-api.yml']]


def get_component_in_current_dir():
    curdir = os.getcwd()
    containingdir = os.path.dirname(curdir)
    return os.path.relpath(curdir, containingdir)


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


class cd:
    def __init__(self, path):
        self.path = os.path.expanduser(path)

    def __exit__(self, etype, value, traceback):
        os.chdir(self.old_path)

    def __enter__(self):
        self.old_path = os.getcwd()
        os.chdir(self.path)

# return a callback-function which executes target_function in a specified environment.
# the function must accept at least a host and a port argument.
# the host and port parameter must be the two last arguments.
# ex: def function(settings, host, port)
def run_function_in_environment(environment, component_name, target_host, target_port, target_function):
    def functionrunner(*args):
        if environment == "local":
            return target_function(*args, host=target_host, port=target_port)

        with NDLASSHTunnel(environment, component_name, target_host, target_port) as tunnel:
            article_api_address, article_api_port = tunnel.local_bind_address, tunnel.local_bind_port

            ret_value = target_function(*args, host=article_api_address, port=article_api_port)
            return ret_value

    return functionrunner
