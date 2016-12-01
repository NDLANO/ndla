#!/usr/bin/env python

import argparse
import sys
from random import randint
from subprocess import call
from ssh_utils import get_servers
import ndla_utils
from tabulate import tabulate


def _get_selection(start, end, default=0):
    print "Select server (%d-%d)[%d]:" % (start, end, default),
    selection = raw_input()
    selection = default if len(selection) == 0 else int(selection)

    if selection > end or selection < start:
        print "Enter a number between %d and %d" % (start, end)
        sys.exit(1)

    return selection


def _find_jumpserver(servers):
    index = [i for i, x in enumerate(servers) if "jumpserver" in x["name"]]
    if not index:
        return None
    return servers.pop(index[0])


def _format_server_list(servers):
    headers = ["#"] + servers[0].keys()
    rows = [[num] + server.values() for num, server in enumerate(servers)]
    return tabulate(rows, headers, tablefmt="plain")

def main(args):
    if '--complete' in args:
        def env_folders():
            return filter(lambda x: x != "local", ndla_utils.env_folders())

        print ' '.join(ndla_utils.autocomplete(args[1:], {1: env_folders()}))
        return 0

    parser = argparse.ArgumentParser()
    parser.add_argument("environment", help="the target environment")
    parser.add_argument("-s", "--service-name", help="which service to ssh into")
    parser.add_argument("-r", "--random", help="select a random instance", action="store_true")
    parser.add_argument("-j", "--jumpserver", help="select the jumpserver", action="store_true")
    parser.add_argument("-f", "--force-update",
                        help="force update the cached server list", action="store_true")
    parser.add_argument("-L", "--listen", metavar="<local port>:<remote host>:<remote port>",
                        help="Specifies that the given port on the local (client) host is to be forwarded to the given host and port on the remote side (equivalent to ssh -L).")
    args = parser.parse_args()

    servers = get_servers(args.environment, args.force_update)

    # Find the jumpserver entry, exit if not found
    jumpserver = _find_jumpserver(servers)
    if not jumpserver:
        print "Could not find jumpserver for environment %s" % (args.environment)
        return 1

    if not args.listen:
        extra_params = []
    else:
        extra_params = ["-L", args.listen]

    if args.jumpserver:
        return call(["ssh"] + extra_params + ["ndla@{}".format(jumpserver["public_ip"])])

    # Only display relevant services (if service_name is set)
    if args.service_name:
        servers = filter(lambda x: args.service_name in x["name"], servers)

    if args.random:
        selection = randint(0, len(servers) - 1)
    else:
        print _format_server_list(servers)
        selection = _get_selection(0, len(servers) - 1)


    print "Selected", servers[selection]
    return call(
        ["ssh", "-o StrictHostKeyChecking=no", "-o UserKnownHostsFile=/dev/null"] + extra_params
        + ["-o", "ProxyCommand ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null ndla@{} nc -w 1 %h 22"
           .format(jumpserver["public_ip"]), "ndla@{}".format(servers[selection]["private_ip"])])


if __name__ == "__main__":
    sys.exit(main(args))
