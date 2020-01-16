#!/usr/bin/env python
# coding=utf-8


from .ndla_utils import env_folders, autocomplete, check_deploy_branch, cd
import random
import socket
import argparse
from . import ssh_utils
import subprocess
from .ndla_utils import warning_message, info_message, milestone_message, error_message
from .componentinfo import ComponentInfo
from . import ndla_settings as settings
import os
import sys
from ruamel import yaml
from . import deploy


def env_to_dict(env):
    d = {}
    for e in env:
        split = e.split('=')
        key = "".join(split[0:1])
        value = "".join(split[1:])
        d[key] = value or None
    return d


def dict_to_env(d):
    env = []
    for key in d:
        val = d.get(key)
        if val:
            env.append('{}={}'.format(key, val))
        else:
            env.append('{}'.format(key))
    return env


class PortToOpen(object):
    def __init__(self,
                 env_name,
                 local_port,
                 remote_port,
                 remote_host,
                 env_value_function=lambda x: "localhost:{}".format(x.local_port)):
        self.env_name = env_name
        self.local_port = local_port
        self.remote_port = remote_port
        self.remote_host = remote_host
        self.env_value = env_value_function(self)


def get_ports_to_open(component, verbose=False):
    avail_random_ports = list(range(10000, 20000))
    random.shuffle(avail_random_ports)

    def get_port(name):
        """Get an available port"""
        for attempt in range(10):
            p = avail_random_ports.pop()
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                s.bind(('127.0.0.1', p))
                s.close()
                if verbose:
                    milestone_message("Choosing port {} for {}".format(p, name))
                return p
            except socket.error as e:
                warning_message("Could not open port {} ({}), choosing another for {}...".format(p, e, name))
        else:
            error_message("Could not find a port, something wrong, quitting...")
            sys.exit(1)

    ports = [
        PortToOpen("SEARCH_SERVER", 9200, 9200,
                   None, lambda x: "http://localhost:{}/".format(x.local_port)),
        PortToOpen("META_PORT", 5432, 5432,
                   None, lambda x: "{}".format(x.local_port)),
        PortToOpen("AUDIO_API_HOST", get_port("audio-api"), 80,
                   "audio-api.ndla-local".format(component)),
        PortToOpen("DRAFT_API_HOST", get_port("draft-api"), 80,
                   "draft-api.ndla-local".format(component)),
        PortToOpen("ARTICLE_API_HOST", get_port("article-api"), 80,
                   "article-api.ndla-local".format(component)),
        PortToOpen("IMAGE_API_HOST", get_port("image-api"), 80,
                   "image-api.ndla-local".format(component)),
        PortToOpen("LEARNINGPATH_API_HOST", get_port("learningpath-api"), 80,
                   "learningpath-api.ndla-local".format(component)),
        PortToOpen("API_GATEWAY_HOST", get_port("api-gateway"), 80,
                   "api-gateway.ndla-local".format(component))
    ]
    return ports


def parse_args(args):
    prog = "ndla run"
    parser = argparse.ArgumentParser(
        prog=prog,
        description="Used to run scala backend components with fewer local dependencies (db and es is required).",
        epilog="""Examples:
        $ {prog} test article-api -p 1234    # Runs article-api on port 1234.
        $ {prog} test image-api -n           # Runs sbt in image-api directory without sbt task.
        """.format(prog=prog),
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("environment", help="The target environment.")
    parser.add_argument("component", help="The component which will be ran.")
    parser.add_argument("-p", "--port", help="Port to run the specified component. Default is 5555.", default=5555)
    parser.add_argument("-v", "--verbose", action="store_true", help="Prints more verbose output.")
    sbt_group = parser.add_mutually_exclusive_group()
    sbt_group.add_argument('-n', '--no-command', action='store_true',
                           help="Launch sbt with no explicit command. Default is 'sbt run'.")
    sbt_group.add_argument('-c', '--sbt-command', help="Launch sbt with specified command. Default is 'sbt run'.")
    return parser.parse_args(args)


def main(main_args):
    if '--complete' in main_args:
        def _env_folders():
            return [x for x in env_folders() if x != "local"]

        print(' '.join(autocomplete(main_args[1:], {1: _env_folders()})))
        return 0

    else:
        check_deploy_branch()

    args = parse_args(main_args[1:])
    component_info = ComponentInfo("local", args.component, None)
    local_config = yaml.safe_load(file(component_info.all_compose_file)).get("services", {}).get(args.component)

    if not component_info:
        return

    info_message("Deploying database, and elasticsearch locally...")
    db = ComponentInfo("local", "postgres", None)
    search = ComponentInfo("local", "search-engine", None)
    deploy.run_local("docker-compose -f {} up -d --no-deps {}".format(db.all_compose_file, db.component_name), {})
    deploy.run_local("docker-compose -f {} up -d --no-deps {}".format(search.all_compose_file, search.component_name), {})

    env = local_config.get('environment', [])
    env_dict = env_to_dict(env)
    port = args.port

    env_dict["NDLA_ENVIRONMENT"] = "local"
    env_dict["APPLICATION_PORT"] = str(port)

    # Get AWS keys from local environment
    env_dict["AWS_ACCESS_KEY_ID"] = os.environ["AWS_ACCESS_KEY_ID"]
    env_dict["AWS_SECRET_ACCESS_KEY"] = os.environ["AWS_SECRET_ACCESS_KEY"]

    # To be able to find sbt
    env_dict["PATH"] = os.environ["PATH"]
    env_dict["HOME"] = os.environ["HOME"]

    component_to_run = ComponentInfo("local", args.component, None)
    component_env_file = "{}/.env".format(component_to_run.build_directory)
    component_env_backup = "{}/.envbackup".format(component_to_run.build_directory)

    tunnel = None
    try:  # Open ssh tunnels to dependencies
        tunnels = []
        for idx, port in enumerate(get_ports_to_open(args.component, args.verbose)):
            env_dict[port.env_name] = "{}".format(port.env_value)
            if port.remote_host:
                tunnels.append({
                    'local_bind_port': port.local_port,
                    'remote_bind_address': port.remote_host,
                    'remote_bind_port': port.remote_port
                })

        tunnel = ssh_utils.NDLASSHMultiTunnel(args.environment, args.component, tunnels)
        milestone_message("Starting tunnel...")
        if args.verbose:
            milestone_message(tunnel)
        tunnel.start()

        if args.verbose:  # Print environment if verbose
            print("\n".join(dict_to_env(env_dict)))

        with cd(component_to_run.build_directory):
            command = 'sbt'
            if args.sbt_command:
                command += ' ' + args.sbt_command
            elif not args.no_command:
                command += ' run'

            # Handle environment file so it won't override our environment
            if os.path.exists(component_env_file):
                warning_message("Found .env file at {}, moving to {}".format(component_env_file, component_env_backup))
                os.rename(component_env_file, component_env_backup)

            if args.verbose:
                print(command)

            subprocess.call(command, shell=True, env=env_dict)
    finally:
        if os.path.exists(component_env_backup):  # Reset environment file if it was found.
            warning_message("Found .env backup file at {}, moving to {}" \
                            .format(component_env_backup, component_env_file))
            os.rename(component_env_backup, component_env_file)

        milestone_message("Closing tunnel: {}".format(tunnel))
        tunnel.finish()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
