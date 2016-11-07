import argparse
import re
import os
import ndla_settings as settings
import fabric.api
import re
import yaml
import sys
from fabric.context_managers import shell_env
from sys import platform
from bunch import bunchify
from termcolor import colored
from sshtunnel import SSHTunnelForwarder


def autocomplete2(args=None, description="", arg_acquisition_methods=[]):
    class NonterminatingArgumentParser(argparse.ArgumentParser):
        def error(self, message):
            pass

    completion_parser = NonterminatingArgumentParser(description='parse for --complete flag', add_help=False)
    completion_parser.add_argument('--complete', action='store_true', help=argparse.SUPPRESS)
    deploy_parser = argparse.ArgumentParser(description=description)
    deploy_parser.add_argument('--complete', action='store_true', help=argparse.SUPPRESS)
    for (name, method) in arg_acquisition_methods:
        arg_name = name.replace("?", "")
        if arg_name != name:
            completion_parser.add_argument(arg_name, nargs='?', action='store')
            deploy_parser.add_argument(arg_name, nargs='?', action='store')
        else:
            completion_parser.add_argument(arg_name, nargs='?', action='store')
            deploy_parser.add_argument(arg_name, action='store')

    completion_parse_result = completion_parser.parse_args(args)
    if not completion_parse_result.complete:
        return deploy_parser.parse_args(args)

    result_dict = vars(completion_parse_result)

    # Call the function of the first argument containing None
    for (name, method) in arg_acquisition_methods:
        arg_name = name.replace("?", "")
        if result_dict[arg_name] == None:
            print method(completion_parse_result)
            break
    return completion_parse_result


def load_yaml_file(filepath):
    with open(filepath, 'r') as stream:
        return yaml.load(stream)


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
    return [name for name in os.listdir(settings.environments_path) if
            os.path.isdir(os.path.join(settings.environments_path, name))]


def get_available_environments(args=[]):
    return " ".join(env_folders())


def get_components_for_environment(environment):
    if environment == settings.local_environment:
        environment = settings.test_environment
    components_path = os.path.join(settings.environments_path, environment)

    components = []
    available_components_pattern = re.compile(r'(^([a-zA-Z0-9-]+).yml$)')
    for root, dir, files in os.walk(components_path):
        components.extend([os.path.join(root, m.group(2)).replace(components_path + '/', "") for m in [available_components_pattern.match(elem) for elem in files] if m])

    return components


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
        with fabric.api.settings(use_ssh_config=True, host_string=component_info.userAtHost), fabric.api.hide('running', 'output'), shell_env(**env_vars):
            output = fabric.api.run(command)

    print output
    return output


def fail_with_message(message):
    print colored(">>> " + message, "red")
    exit(1)


def milestone_message(message):
    print colored(">>> " + message, "green")


def log_message(message):
    print ">>> " + message


def setup_ssh_forwarding(environment, remote_host, remote_port):
    class SSHForwarder:
        def __init__(self, environment, remote_host, remote_port):
            if environment == settings.local_environment:
                self.host, self.port = remote_host, remote_port
                self._forwarder = None
            else:
                self._forwarder = SSHTunnelForwarder('api-%s' % environment, ssh_username="ndla", remote_bind_address=(remote_host, remote_port))
                if not self._forwarder:
                    fail_with_message("Failed to set up ssh tunnel!")
                self._forwarder.start()

        def __del__(self):
            if self._forwarder:
                self._forwarder.stop()

        @property
        def host(self):
            if not self._forwarder:
                return self.host
            return self._forwarder.local_bind_host

        @property
        def port(self):
            if not self._forwarder:
                return self.port
            return self._forwarder.local_bind_port

    return SSHForwarder(environment, remote_host, remote_port)
