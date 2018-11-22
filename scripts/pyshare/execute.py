#!/usr/bin/env python

import argparse
import sys
import re
from multiprocessing.dummy import Pool
from subprocess import call, Popen, PIPE
from getpass import getpass
from .ssh_utils import get_servers, find_jumpserver, build_ssh_into_component_server_command

def execute_command(jumpserver_ip, server, command, run_as_root=False, root_pwd=None):
    if run_as_root:
        command = ["sudo -S"] + command

    cmd = build_ssh_into_component_server_command(jumpserver_ip, server["private_ip"]) + command
    output = Popen(cmd, stdin=PIPE, stdout=PIPE, stderr=PIPE)
    if run_as_root:
        output.stdin.write(bytes("{}\n".format(root_pwd), "utf-8"))

    server["result"] = {
        "stdout": output.stdout.read().decode("utf-8"),
        "stderr": output.stderr.read().decode("utf-8")
    }
    return server

def main(main_args):
    def parse_arguments():
        parser = argparse.ArgumentParser(description='Benchmark ndla services')
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("service", help="Execute command on the services matching this regex")
        parser.add_argument("command", nargs=argparse.REMAINDER, help="The command to execute")

        parser.add_argument("-r", "--root", dest="root", action="store_true", help="Run command as root")
        parser.set_defaults(feature=False)

        return parser.parse_args(main_args[1:])


    args = parse_arguments()

    try:
        service = re.compile(args.service)
    except:
        print("Invalid regex for service..")
        return 1

    servers = get_servers(args.environment, True)
    jumpserver = find_jumpserver(servers, remove_from_list=False)["public_ip"]
    servers = [s for s in servers if service.match(s["name"]) is not None]

    if args.root:
        root_pwd = getpass("root passwd: ")
    else:
        root_pwd = None

    p = Pool(len(servers))

    results = p.map(lambda s: execute_command(jumpserver, s, args.command, args.root, root_pwd), servers)
    for result in results:
        print(("{name}  -  {ip}  -  {instid}".format(name=result["name"], ip=result["private_ip"], instid=result["instance_id"])))
        print((result["result"]["stdout"]), end=' ')
        print("------\n")


if __name__ == "__main__":
    main(sys.argv[1:])
