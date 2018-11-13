#!/usr/bin/env python

import argparse
import sys
from random import randint
from subprocess import call

from .ndla_utils import env_folders, autocomplete, get_selection, check_deploy_branch
from .ssh_utils import get_servers, find_jumpserver, build_ssh_into_component_server_command, format_server_list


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

    servers = get_servers(args.environment, args.force_update)

    # Find the jumpserver entry, exit if not found
    jumpserver = find_jumpserver(servers)
    if not jumpserver:
        print("Could not find jumpserver for environment %s" % (args.environment))
        return 1

    if not args.listen:
        extra_params = []
    else:
        extra_params = []
        list(map(lambda x: extra_params.extend(["-L", x]), args.listen))

    if args.jumpserver:
        return call(["ssh"] + extra_params + ["ndla@{}".format(jumpserver["public_ip"])])

    # Only display relevant services (if service_name is set)
    if args.service_name:
        servers = [x for x in servers if args.service_name in x["name"]]

    if args.random:
        selection = randint(0, len(servers) - 1)
    else:
        print(format_server_list(servers))
        selection = get_selection("Select server", 0, len(servers) - 1)

    print("Selected", servers[selection])
    return call(build_ssh_into_component_server_command(jumpserver["public_ip"],
                                                        servers[selection]["private_ip"],
                                                        extra_params))


if __name__ == "__main__":
    sys.exit(main(args))
