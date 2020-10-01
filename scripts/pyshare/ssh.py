#!/usr/bin/env python

import argparse
import sys
from random import randint
from subprocess import call

from .ndla_utils import env_folders, autocomplete, get_selection, check_deploy_branch
from .ssh_utils import get_servers, find_jumpserver, build_ssh_into_component_server_command, format_server_list
from .ndla_utils import settings
from .kubectl import Pods, format_pod_list


def main(args):
    if '--complete' in args:
        def _env_folders():
            return [x for x in env_folders() if x != "local"]

        print(' '.join(autocomplete(args[1:], {1: _env_folders()})))
        return 0

    else:
        check_deploy_branch()

    parser = argparse.ArgumentParser()
    parser.add_argument("environment", help="the target environment")
    parser.add_argument("-s", "--service-name", help="which service to ssh into")
    parser.add_argument("-r", "--random", help="select a random instance", action="store_true")
    parser.add_argument("-j", "--jumpserver", help="select the jumpserver", action="store_true")
    parser.add_argument("-f", "--force-update",
                        help="force update the cached server list", action="store_true")
    parser.add_argument("-L", "--listen", metavar="<local port>:<remote host>:<remote port>", action="append",
                        help="Specifies that the given port on the local (client) host is to be forwarded to the given host and port on the remote side (equivalent to ssh -L).")
    args = parser.parse_args()

    if args.environment == settings.local_environment:
        print("Only for remote servers. Use docker ps to get local servers.")
        return

    cli = Pods(args.environment)
    pods = cli.get()

    # Only display relevant services (if service_name is set)
    if args.service_name:
        pods = [x for x in pods if args.service_name in x["name"]]
    print(format_pod_list(pods))

    selection = get_selection("Select pod", 0, len(pods) - 1)

    print("Selected", pods[selection].get('name'))
    print("Use ctrl-d (or `exit`) to terminate shell...")
    cli.exec(pods[selection].get('name'), command='sh')

if __name__ == "__main__":
    sys.exit(main(args))
