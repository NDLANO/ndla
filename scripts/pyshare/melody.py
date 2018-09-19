#!/usr/bin/env python

import argparse
import requests
import sys

import ndla_settings as settings
from ndla_boto3 import AWSClient
from ndla_utils import milestone_message, error_message, env_folders, autocomplete, get_selection, check_deploy_branch
from ssh_utils import get_servers, format_server_list
from ssh_utils import NDLASSHTunnel


class Mocktunnel:
    def __init__(self):
        self.local_bind_address = "localhost"
        self.local_bind_port = 8001


def setup_tunnel(env_name, server, server_number):
    milestone_message("Setting up tunnel to server {} at {} for environment {}".format(server["name"], server["private_ip"], env_name))

    if env_name == settings.local_environment:
        print "local"
    else:
        AWSClient().login(env_name)
        try:
            with NDLASSHTunnel(env_name, "api-gateway", "localhost", 80, server_number) as tunnel:
                print "Open browser at address http://{}:{}/monitoring to view javamelody data.".format("127.0.0.1", tunnel.local_bind_port)
                tunnel.proc.wait()

        except requests.exceptions.Timeout:
            error_message('Connection to server timed out')
            raise
        except requests.exceptions.ConnectionError:
            error_message('Failed to reach server')
            raise
        except:
            milestone_message('Closed tunnel to remote server.')


def main(args):
    if '--complete' in args:
        def _env_folders():
            return filter(lambda x: x != "local", env_folders())

        print ' '.join(autocomplete(args[1:], {1: _env_folders()}))
        return 0

    else:
        check_deploy_branch()

    parser = argparse.ArgumentParser()
    parser.add_argument("environment", help="the target environment")
    parser.add_argument("-s", "--service-name", help="which service to ssh into")
    parser.add_argument("-r", "--random", help="select a random instance", action="store_true")
    parser.add_argument("-f", "--force-update",
                        help="force update the cached server list", action="store_true")

    args = parser.parse_args()

    if args.environment == settings.local_environment:
        print "Only for remote servers. Use docker ps to get local servers."
        return

    servers = get_servers(args.environment, args.force_update)

    # Only display relevant services (if service_name is set)
    if args.service_name:
        servers = filter(lambda x: args.service_name in x["name"], servers)

    print format_server_list(servers)
    selection = get_selection("Select server", 0, len(servers) - 1)

    print "Selected", servers[selection]
    setup_tunnel(args.environment, servers[selection], servers[selection] in enumerate(servers))


if __name__ == "__main__":
    main(sys.argv[1:])
