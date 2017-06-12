#!/usr/bin/env python

import fabric.api
import fabric.network
import ssh_utils
import sys

__USER = "ndla"
__SCRIPT_FILE = "jumpserver_docker_version.py"


def get_container_versions(env_name):
    servers = ssh_utils.get_servers_uncached(env_name)
    jumpserver = ssh_utils.find_jumpserver(servers)

    server_d = {x["private_ip"]: x for x in servers}
    ip_args = ' '.join(server_d.keys())

    jumpserver_script_location = "/home/{}/{}".format(__USER, __SCRIPT_FILE)
    host_string = "{}@{}".format(__USER, jumpserver["public_ip"])

    # Connect to the jumpserver, and call the script with all current private IPs as arguments.
    # The result is a string containing the container version for all IPs.
    # This assumes only one container per server.
    with fabric.api.settings(host_string=host_string),\
            fabric.api.hide("running", "output"):
        container_info_string = fabric.api.run("python {} {}".format(jumpserver_script_location, ip_args))

    # Each line in 'container_info_string' is on the form '<ip>\t<version>'.
    # These lines are spilt up and cleaned.
    container_info_list = [map(str.strip, x.split('\t')) for x in container_info_string.split('\n')]

    base_string = "{:<31}  {:<20}  {:<15}  {:<15}\n"
    output = []

    # Add every server with a container version to the output string.
    for c_info in container_info_list:
        ip = c_info[0]
        name = server_d[ip]["name"]
        i_id = server_d[ip]["instance_id"]
        version = c_info[1].split(':')[1]
        output.append(base_string.format(name, i_id, ip, version))

    # If, for some reason (e.g. thread errors), the container version for a given IP was not returned,
    # the name, instance ID and IP are still added to the output.
    servers_with_no_version = list(set(server_d.keys()) - set(x[0] for x in container_info_list))
    for ip in servers_with_no_version:
        server = server_d[ip]
        output.append(base_string.format(
            server["name"],
            server["instance_id"],
            ip,
            "[NOT FOUND]"
        ))

    output.sort()
    print base_string.format("NAME", "INSTANCE_ID", "IP", "IMAGE_VERSION") + ''.join(output)


if __name__ == '__main__':
    sys.exit(get_container_versions(sys.argv[1:]))
