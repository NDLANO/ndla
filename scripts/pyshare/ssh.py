#!/usr/bin/env python

import argparse
import json
import os
import sys
from random import randint
from subprocess import call
from time import time

import ndla_utils
from ndla_boto3 import AWSClient

_serverlist_file = "/tmp/ndlaservers"
_local_file_update_interval = 60 * 30  # 30 minutes


def _store_local(servers, env):
    obj = json.dumps({
        "updated": int(time()),
        "servers": servers
    }, indent=4)

    with open("%s.%s" % (_serverlist_file, env), "w") as f:
        f.write(obj)


def _get_local(env):
    filename = "%s.%s" % (_serverlist_file, env)

    if not os.path.isfile(filename):
        return None

    f = open(filename, "r")
    return json.loads(f.read())


def retrieve_server_list(env):
    servers = []
    AWSClient().login(env)
    instances = AWSClient().ec2_resource.instances.filter(
        Filters=[{"Name": "instance-state-name", "Values": ["running"]}])
    for instance in instances:
        tags = {k: v for k, v in map(lambda x: (x["Key"].lower(), x["Value"]), instance.tags)}

        if tags["environment"] != env:
            continue

        xstr = lambda s: s or ""
        entry = {"name": tags["name"], "public_ip": xstr(instance.public_ip_address),
                 "private_ip": instance.private_ip_address, "instance_id": instance.instance_id}
        servers.append(entry)

    servers = sorted(servers, key=lambda x: x["name"])
    _store_local(servers, env)
    return servers


def get_servers(env, force_update):
    if force_update:
        return retrieve_server_list(env)

    obj = _get_local(env)
    if not obj:
        return retrieve_server_list(env)

    if int(time()) - obj["updated"] > _local_file_update_interval:
        return retrieve_server_list(env)

    return obj["servers"]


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

def get_public_ip_for_component(env, component_name):
    servers = get_servers(env, True)
    index = [i for i, x in enumerate(servers) if component_name in x["name"]]
    if not index:
        return None
    return servers.pop(index[0]).get("public_ip")

def _format_server_list(servers):
    if len(servers) < 1:
        return None

    try:
        from prettytable import PrettyTable
        headers = ["#"] + servers[0].keys()
        t = PrettyTable(headers)
        for num, server in enumerate(servers):
            t.add_row([num] + server.values())
        return t
    except ImportError:
        return "\n".join(["%d %s" % (num, str(server)) for num, server in enumerate(servers)])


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
                        help="force update the local server list (%s.environment)" % _serverlist_file,
                        action="store_true")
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
        ["ssh"] + extra_params + ["-o", "ProxyCommand ssh ndla@{} nc -w 1 %h 22".format(jumpserver["public_ip"]),
                                  "ndla@{}".format(servers[selection]["private_ip"])])


if __name__ == "__main__":
    sys.exit(main(args))
