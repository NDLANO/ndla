#!/usr/bin/env python

import fabric.api
import fabric.network
import ssh_utils
import sys
import tabulate

__USER = "ndla"
__SCRIPT_FILE = "jumpserver_docker_version.py"


def __construct_output_string_list(container_info_string, server_dict):
    container_string_list = []

    # Split up and clean up the information string,
    # and save them so the IPs can be used as a lookup key.
    container_info_dict = {
        x[0]: x[1].split(':')[1]
        for x in
        [map(str.strip, x.split('\t')) for x in container_info_string.split('\n')]
    }

    # Loop through all servers, instead of the result IPs, in case one or more containers didn't respond.
    for ip in server_dict.keys():
        if ip in container_info_dict:
            version = container_info_dict[ip]
        else:
            version = "[NOT FOUND]"

        name = server_dict[ip]["name"]
        i_id = server_dict[ip]["instance_id"]
        container_string_list.append([name, i_id, ip, version])

    return sorted(container_string_list, key=(lambda x: x[0]))


def __format_output_string(container_string_list):
    rows = [[num] + vals for num, vals in enumerate(container_string_list)]
    headers = ["#", "NAME", "INSTANCE_ID", "IP", "IMAGE_VERSION"]
    return tabulate.tabulate(rows, headers, tablefmt="plain")


def get_container_versions(env_name):
    servers = ssh_utils.get_servers_uncached(env_name)
    jumpserver = ssh_utils.find_jumpserver(servers)

    server_dict = {x["private_ip"]: x for x in servers}
    ip_args = ' '.join(server_dict.keys())

    jumpserver_script_location = "/home/{}/{}".format(__USER, __SCRIPT_FILE)
    host_string = "{}@{}".format(__USER, jumpserver["public_ip"])

    # Connect to the jumpserver, and call the script with all current private IPs as arguments.
    # The result is a string containing the container version for all IPs.
    # This assumes only one container per server.
    with fabric.api.settings(host_string=host_string),\
            fabric.api.hide("running", "output"):
        container_info_string = fabric.api.run("python {} {}".format(jumpserver_script_location, ip_args))

    output_string_list = __construct_output_string_list(container_info_string, server_dict)
    formatted_output_string = __format_output_string(output_string_list)

    print formatted_output_string


if __name__ == '__main__':
    sys.exit(get_container_versions(sys.argv[1:]))
