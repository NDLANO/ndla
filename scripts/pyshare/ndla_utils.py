import os
import random
import re
import string
import fabric.api
import yaml
import signal
from sys import platform
from fabric.context_managers import shell_env
from termcolor import colored
from subprocess import Popen
from time import sleep

import ndla_settings as settings
from ssh import get_servers


def get_bind_port(component, environment):
    environment_dir = os.path.join(settings.environments_path, environment)
    with open(os.path.join(environment_dir, component + ".yml"), 'r') as stream:
        yamlcontent = yaml.load(stream)
        return yamlcontent[component.replace("ndla/", "")]["ports"][0].split(":")[0]


def component_has_env_variable(component, environment, variable):
    environment_dir = os.path.join(settings.environments_path, environment)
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


def get_components_for_environment(environment):
    components_path = os.path.join(settings.environments_path, environment)

    components = []
    available_components_pattern = re.compile(r'(^([a-zA-Z0-9-]+).yml$)')
    for root, dir, files in os.walk(components_path):
        components.extend([os.path.join(root, m.group(2)).replace(components_path + '/', "") for m in
                           [available_components_pattern.match(elem) for elem in files] if m])

    return components


def get_component_in_current_dir():
    curdir = os.getcwd()
    containingdir = os.path.dirname(curdir)
    component = os.path.relpath(curdir, containingdir)
    return "ndla/{}".format(component)


def get_host_address(component_info):
    linux_command = "ip -4 -o addr show docker0 | awk '{print $4}' | cut -d'/' -f1"
    osx_command = "docker-machine ip $(docker-machine active)"
    remote_command = "ip -4 -o addr show eth0 | awk '{print $4}' | cut -d'/' -f1"

    if component_info.is_local_env():
        if platform.lower().startswith("linux"):
            return api_run(component_info, linux_command)
        return api_run(component_info, osx_command)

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


def milestone_message(message):
    print colored(">>> " + message, "green")


def warning_message(message):
    print colored(">>> " + message, "yellow")


def log_message(message):
    print ">>> " + message

class NDLASSHTunnel:
    def __init__(self, env, service_name, remote_bind_addres, remote_bind_port):
        all_servers = get_servers(env, True)
        servers = filter(lambda x: service_name.lower() in x["name"].lower(), all_servers)
        jumpserver = filter(lambda x: "jumpserver" in x["name"].lower(), all_servers)

        if len(servers) < 1 or len(jumpserver) < 1:
            raise Exception("Could not find servers (%d) or jumpserver (%d)" % (len(servers), len(jumpserver)))

        self.local_bind_address = "localhost"
        self.local_bind_port = random.randint(20000, 40000)
        jumpserver = jumpserver[0]

        self.ssh_command = ["ssh", "-N"] + \
                           ["-L", "%s:%d:%s:%d" % (self.local_bind_address, self.local_bind_port, remote_bind_addres, remote_bind_port)] + \
                           ["-o", "ProxyCommand ssh ndla@{} nc -w 1 %h 22".format(jumpserver["public_ip"]),
                            "ndla@{}".format(servers[0]["private_ip"])]

    def _start(self):
        self.proc = Popen(self.ssh_command, stdout=open(os.devnull, "w"), stderr=open(os.devnull, "w"))
        sleep(1.0)
        return self

    def __enter__(self):
        return self._start()

    def __exit__(self, exc_type, exc_value, traceback):
        os.kill(self.proc.pid, signal.SIGINT)
