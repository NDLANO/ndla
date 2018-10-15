import json
import signal
import random
import os
import socket
from subprocess import Popen
import tabulate
from time import sleep, time
from ndla_boto3 import AWSClient
import paramiko
import getpass
import datetime
import pytz

tabulate.PRESERVE_WHITESPACE = True
_serverlist_file = "/tmp/ndlaservers"


def get_running_ec2_instances(env):
    servers = []
    AWSClient().login(env)
    instances = AWSClient().ec2_resource.instances.filter(
        Filters=[{"Name": "instance-state-name", "Values": ["running"]}])

    for instance in instances:
        instance_tags = getattr(instance, "tags") or []
        tags = {k: v for k, v in map(lambda x: (x["Key"].lower(), x["Value"]), instance_tags)}
        if tags.get("environment", "unknown") != env:
            continue
        servers.append({
            "name": tags["name"],
            "instance": instance,
        })

    return servers


def format_server_list(servers):
    headers = ["#"] + servers[0].keys()
    rows = [[num] + server.values() for num, server in enumerate(servers)]
    return tabulate.tabulate(rows, headers, tablefmt="plain")


def get_servers_uncached(env):
    def _store_local(servers, env):
        obj = json.dumps({
            "updated": int(time()),
            "servers": servers
        }, indent=4)

        with open("%s.%s" % (_serverlist_file, env), "w") as f:
            f.write(obj)

    servers = []
    for server in get_running_ec2_instances(env):
        xstr = lambda s: s or ""
        instance = server["instance"]

        def timedelta_to_days_hours_minutes(td):
            return td.days, td.seconds // 3600, (td.seconds // 60) % 60, td.seconds % 60

        up_days, up_hours, up_minutes, up_seconds = timedelta_to_days_hours_minutes(
            datetime.datetime.now(pytz.utc) - instance.launch_time)

        entry = {"name": server["name"].split(".")[1],
                 "public_ip": xstr(instance.public_ip_address),
                 "private_ip": instance.private_ip_address,
                 "instance_id": instance.instance_id,
                 "ami": instance.image_id,
                 "uptime": "{days: >3} days {hours: >2}h:{minutes: >2}m:{seconds: >2}s".format(days=up_days,
                                                                                               hours=up_hours,
                                                                                               minutes=up_minutes,
                                                                                               seconds=up_seconds),
                 }
        servers.append(entry)

    servers = sorted(servers, key=lambda x: x["name"])
    _store_local(servers, env)
    return servers


def get_servers(env, force_update):
    def _get_local(env):
        filename = "%s.%s" % (_serverlist_file, env)

        if not os.path.isfile(filename):
            return None

        f = open(filename, "r")
        return json.loads(f.read())

    local_file_update_interval = 60 * 30  # 30 minutes
    if force_update:
        return get_servers_uncached(env)

    obj = _get_local(env)
    if not obj:
        return get_servers_uncached(env)

    if int(time()) - obj["updated"] > local_file_update_interval:
        return get_servers_uncached(env)

    return obj["servers"]


def build_ssh_into_component_server_command(jumpserver_ip, target_host_private_ip, extra_arguments=None):
    return ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null"] + (extra_arguments or []) + \
           ["-o",
            "ProxyCommand ssh -W %h:%p -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null ndla@{}".format(
                jumpserver_ip),
            "ndla@{}".format(target_host_private_ip)]


def find_jumpserver(servers, remove_from_list=True):
    index = [i for i, x in enumerate(servers) if "jumpserver" in x["name"]]
    if not index:
        return None
    if remove_from_list:
        return servers.pop(index[0])
    return servers[index[0]]


class NDLASSHTunnel:
    def __init__(self, env, service_name, remote_bind_address, remote_bind_port, local_bind_port=None, server_number=0, force_update=True):
        all_servers = get_servers(env, force_update)
        servers = filter(lambda x: service_name.lower() in x["name"].lower(), all_servers)
        jumpserver = find_jumpserver(all_servers)

        if len(servers) < 1 or not jumpserver:
            raise Exception("Missing servers for component %s (found %d) or jumpserver (found %d)" % (service_name,
                                                                                                      len(servers),
                                                                                                      len(jumpserver)))

        self.local_bind_address = "localhost"
        self.local_bind_port = local_bind_port or random.randint(20000, 40000)
        self.remote_bind_address = remote_bind_address
        self.remote_bind_port = remote_bind_port

        ssh_forwarding_option = ["-L", "%s:%d:%s:%d" % (self.local_bind_address,
                                                        self.local_bind_port,
                                                        remote_bind_address,
                                                        remote_bind_port)]

        self.ssh_command = build_ssh_into_component_server_command(jumpserver["public_ip"],
                                                                   servers[server_number]["private_ip"],
                                                                   ["-N"] + ssh_forwarding_option)

    def __wait_for_socket_to_open(self):
        retry = 0
        retry_limit = 20
        for retry in range(1, retry_limit + 1):
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex((self.local_bind_address, self.local_bind_port))
            sock.close()

            if result == 0:
                return True

            sleep(0.3)

        raise Exception("Socket for {tunnel} could not be connected to after {retries} retries...".format(
            tunnel=self,
            retries=retry))

    def __str__(self):
        return "Remote: {remote_addr}:{remote_port} -> Local: {local_addr}:{local_port}" \
            .format(remote_addr=self.remote_bind_address,
                    remote_port=self.remote_bind_port,
                    local_addr=self.local_bind_address,
                    local_port=self.local_bind_port)

    def start(self):
        self.proc = Popen(self.ssh_command, stdout=open(os.devnull, "w"), stderr=open(os.devnull, "w"))
        self.__wait_for_socket_to_open()
        return self

    def finish(self):
        os.kill(self.proc.pid, signal.SIGINT)

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc_value, traceback):
        self.finish()

    def __del__(self):
        if getattr(self, "proc", None):
            self.finish()


class SFTPClient:
    """Returns an instance of paramiko SFTPClient: http://docs.paramiko.org/en/2.0/api/sftp.html#paramiko.sftp_client.SFTPClient"""

    def __init__(self, hostname, username):
        self.hostname = hostname
        self.username = username
        self.host_key = None

        host_keys = paramiko.util.load_host_keys(os.path.expanduser('~/.ssh/known_hosts'))
        if self.hostname in host_keys:
            hostkeytype = host_keys[self.hostname].keys()[0]
            self.host_key = host_keys[self.hostname][hostkeytype]

    def __enter__(self):
        password = getpass.getpass('Password for %s@%s: ' % (self.username, self.hostname))
        self.transport = paramiko.Transport((self.hostname, 22))
        self.transport.connect(self.host_key, self.username, password)
        return paramiko.SFTPClient.from_transport(self.transport)

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.transport.close()
