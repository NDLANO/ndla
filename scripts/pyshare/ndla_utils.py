import argparse
import os
import deploy_settings as settings
import fabric.api
from fabric.context_managers import shell_env
from sys import platform
from bunch import bunchify
from termcolor import colored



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


def load_properties_file(filepath):
    params = bunchify({})

    # This regular expression matches a line containing a "key = value"-pair,
    # with an arbitrary number of whitespace characters before and after
    # the key, and before the value. Every character until newline is treated
    # as part of the value. The key can be accessed as group 1 of the
    # expression, and the value as group 2.
    key_value_pattern = re.compile(r"^\s*([^=\s]+)\s*=\s*(.*)$")
    with open(filepath) as f:
        lines = f.readlines()
        for line in lines:
            match = key_value_pattern.match(line)
            if match:
                # .properties file may contain environment variables, which needs to be resolved
                resolved_val = re.sub(r"\$([a-zA-Z0-9_]+)", lambda x: os.environ.get(x.group(1)), match.group(2))
                params[match.group(1)] = resolved_val

    return params


def autocomplete(args, available_values):
    if len(args) > len(available_values):
        return []
    else:
        return available_values[len(args)]

        
def get_available_environments(args=[]):
    return " ".join(os.listdir(settings.environments_path))


def get_components_for_environment(environment):
    components_path = os.path.join(settings.environments_path, environment)
    dir_contents = os.listdir(components_path)

    # find all files matching '*.properties' in specified environment folder
    available_components_pattern = re.compile(r'(^([a-zA-Z0-9-]+).properties$)')
    components = [m.group(2) for m in [available_components_pattern.match(elem) for elem in dir_contents] if m]
    return components


def get_component_in_current_dir():
    curdir = os.getcwd()
    containingdir = os.path.dirname(curdir)
    component = os.path.relpath(curdir, containingdir)
    return "ndla/{}".format(component)


# TODO: Refactor, so only one
def get_host_address_for_deployment(deployment):
    linux_command = "ip -4 -o addr show docker0 | awk '{print $4}' | cut -d'/' -f1"
    osx_command = "docker-machine ip $(docker-machine active)"
    remote_command = "ip -4 -o addr show eth0 | awk '{print $4}' | cut -d'/' -f1"

    if deployment.is_local_deploy():
        if platform.lower().startswith("linux"):
            return api_run(deployment, linux_command)
        return api_run(deployment, osx_command)

    return api_run(deployment, remote_command)


def api_run(deployment, command, env_vars=None):
    if not env_vars:
        env_vars = {}

    if deployment.environment == "local":
        with fabric.api.hide('running'), shell_env(**env_vars):
            return fabric.api.local(command, capture=True)
    else:
        with fabric.api.settings(use_ssh_config=True, host_string=deployment.server), fabric.api.hide('running'), fabric.api.hide('output'), shell_env(**env_vars):
            return fabric.api.run(command)


def get_host_address(environment, properties):
    if environment == "local":
        if platform.lower().startswith("linux"):
            with fabric.api.hide('running', 'output'):
                ip = fabric.api.local("ip -4 -o addr show docker0 | awk '{print $4}' | cut -d'/' -f1", capture=True)
                return ip
        else:
            with fabric.api.hide('running', 'output'):
                ip = fabric.api.local("docker-machine ip $(docker-machine active)", capture=True)
                return ip
    else:
        host_addr = ""
        with fabric.api.settings(use_ssh_config=True, host_string=properties.EC2_CONTAINER), fabric.api.hide('output','running'):
            host_addr = fabric.api.run("ip -4 -o addr show eth0 | awk '{print $4}' | cut -d'/' -f1")
        return host_addr


def fail_with_message(message):
    print colored(">>> " + message, "red")
    exit(1)


def milestone_message(message):
    print colored(">>> " + message, "green")


def log_message(message):
    print ">>> " + message
