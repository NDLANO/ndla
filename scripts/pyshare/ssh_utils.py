import json
import signal
import traceback
import random
import os
import socket
from subprocess import Popen
import tabulate
from time import sleep, time
from .ndla_boto3 import AWSClient
import paramiko
import getpass
import datetime
import pytz
from .kubectl import Kubectl, Pods
from .ndla_utils import random_string
from . import ndla_settings as settings

tabulate.PRESERVE_WHITESPACE = True
_serverlist_file = "/tmp/ndlaservers"


def get_running_ec2_instances(env):
    servers = []
    with AWSClient(env, "eu-central-1") as client:
        instances = client.ec2_resource.instances.filter(
            Filters=[{"Name": "instance-state-name", "Values": ["running"]}])

        for instance in instances:
            instance_tags = getattr(instance, "tags") or []
            tags = {k: v for k, v in [(x["Key"].lower(), x["Value"]) for x in instance_tags]}
            if tags.get("environment", "unknown") != env:
                continue
            servers.append({
                "name": tags["name"],
                "instance": instance,
            })

        return servers


def format_server_list(servers):
    headers = ["#"] + list(servers[0].keys())
    rows = [[num] + list(server.values()) for num, server in enumerate(servers)]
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


class NDLASSHMultiTunnel:
    def __init__(self,
                 env,
                 service_name,
                 tunnels,
                 server_number=0,
                 force_update=True):
        """Takes a list of dictionaries in following with the following fields to open multi port tunnel
        {
            'local_bind_port': 1234,
            'remote_bind_address': 'data-article-api.ndla-local',
            'remote_bind_port': 5432
        }
        """

        self.service_name = service_name
        all_servers = get_servers(env, force_update)
        jumpserver = find_jumpserver(all_servers)
        servers = [x for x in all_servers if service_name.lower() in x["name"].lower()]
        options = []
        self.tunnels = []

        if len(servers) < 1 or not jumpserver:
            raise Exception("Missing servers for component %s (found %d) or jumpserver (found %d)" % (
                service_name, len(servers), len(jumpserver)))

        for tunnel_setting in tunnels:
            self.process = None
            self.local_bind_address = "localhost"
            self.local_bind_port = tunnel_setting.get("local_bind_port") or random.randint(20000, 40000)
            self.remote_bind_address = tunnel_setting.get("remote_bind_address")
            self.remote_bind_port = tunnel_setting.get("remote_bind_port")

            ssh_forwarding_option = ["-L", "%s:%d:%s:%d" % (self.local_bind_address,
                                                            self.local_bind_port,
                                                            self.remote_bind_address,
                                                            self.remote_bind_port)]
            options.extend(ssh_forwarding_option)
            self.tunnels.append({
                'local_bind_address': self.local_bind_address,
                'local_bind_port': self.local_bind_port,
                'remote_bind_address': self.remote_bind_address,
                'remote_bind_port': self.remote_bind_port
            })

        self.ssh_command = build_ssh_into_component_server_command(jumpserver["public_ip"],
                                                                   servers[server_number]["private_ip"],
                                                                   ["-N"] + options)

    def __wait_for_socket_to_open(self):
        retry = 0
        retry_limit = 20
        for retry in range(1, retry_limit + 1):
            results = []

            for tunnel in self.tunnels:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                result = sock.connect_ex((tunnel.get('local_bind_address'), tunnel.get('local_bind_port')))
                sock.close()
                results.append(result)

            if len([x for x in results if x != 0]) == 0:
                return True

            sleep(0.3)

        raise Exception("Socket for {tunnel} could not be connected to after {retries} retries...".format(
            tunnel=self,
            retries=retry))

    def __str__(self):
        string_rep = "Service '{service}' =>".format(service=self.service_name)
        for tunnel in self.tunnels:
            string_rep += '\n\t Remote: {rem_host}:{rem_port} -> Local: {loc_host}:{loc_port}'.format(
                rem_host=tunnel.get("remote_bind_address"),
                rem_port=tunnel.get("remote_bind_port"),
                loc_host=tunnel.get("local_bind_address"),
                loc_port=tunnel.get("local_bind_port"))
        return string_rep

    def start(self):
        self.process = Popen(self.ssh_command, stdout=open(os.devnull, "w"), stderr=open(os.devnull, "w"))
        self.__wait_for_socket_to_open()
        return self

    def finish(self):
        os.kill(self.process.pid, signal.SIGINT)

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc_value, traceback):
        self.finish()

    def __del__(self):
        if getattr(self, "proc", None):
            self.finish()


class NDLASSHTunnel(NDLASSHMultiTunnel):
    def __init__(self,
                 env,
                 service_name,
                 remote_bind_address,
                 remote_bind_port,
                 local_bind_port=None,
                 server_number=0,
                 force_update=True):
        tunnels = [{
            'remote_bind_address': remote_bind_address,
            'remote_bind_port': remote_bind_port,
            'local_bind_port': local_bind_port
        }]
        NDLASSHMultiTunnel.__init__(self,
                                    env,
                                    service_name,
                                    tunnels,
                                    server_number,
                                    force_update)


class PortForward:
    def __init__(self, env, remote_host, remote_port, local_port=None):
        self.remote_host = remote_host
        self.remote_port = remote_port
        self.local_bind_port = local_port or random.randint(20000, 40000)
        self.local_bind_address = "localhost"
        self.pod_port = 4444
        self.env = env

        self.retry_counter = 0
        self.retry_limit = 20

        self.p = None

        pod_name = "port-forward-{}".format(random_string(5).lower())
        command = "socat TCP-LISTEN:{proxy_port},fork TCP:{rmt_host}:{rmt_port}".format(proxy_port=self.pod_port,
                                                                                        rmt_host=self.remote_host,
                                                                                        rmt_port=self.remote_port)
        self.pod_name = Kubectl(self.env).run(pod_name, "alpine/socat", command)

    def __enter__(self):
        return self.start()

    def start(self):
        self.p = Pods(self.env).port_forward(self.local_bind_port, self.pod_name, self.pod_port)
        while not self.__check_socket_open():
            sleep(0.3)
        return self

    def close(self):
        self.p.kill()
        Pods(self.env).delete(self.pod_name)

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type and exc_val and exc_tb:
            traceback.print_tb(exc_tb)
            print(exc_val)

        self.close()

    def __check_socket_open(self):
        if self.retry_counter > self.retry_limit:
            self.p.kill()
            Pods(self.env).delete(self.pod_name)
            raise Exception(f"Too many retries to open connection to '{self.pod_name}'...")

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex((self.local_bind_address, self.local_bind_port))
        sock.close()

        self.retry_counter += 1
        return result == 0


class DbTunnel:
    """Opens a tunnel to database of component"""

    def __init__(self, environment, component, db_secrets):
        self.environment = environment
        self.component = component
        self.db_secrets = db_secrets
        self.tunnel = None

    def __enter__(self):
        def k8s_enter():
            self.tunnel = PortForward(self.environment, self.db_secrets['host'], self.db_secrets['port'])
            return self.tunnel.__enter__()

        def ec2_enter():
            self.tunnel = NDLASSHTunnel(self.environment, self.component, self.db_secrets['host'],
                                        int(self.db_secrets['port']))
            return self.tunnel.__enter__()

        if settings.env_is_k8s_enabled(self.environment):
            return k8s_enter()
        elif self.environment == settings.local_environment:
            class FakeDbTunnel:
                local_bind_address = "localhost"
                local_bind_port = 5432

            return FakeDbTunnel()
        else:
            return ec2_enter()

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.tunnel:
            self.tunnel.__exit__(exc_type, exc_val, exc_tb)


class SFTPClient:
    """Returns an instance of paramiko SFTPClient: http://docs.paramiko.org/en/2.0/api/sftp.html#paramiko.sftp_client.SFTPClient"""

    def __init__(self, hostname, username):
        self.hostname = hostname
        self.username = username
        self.host_key = None

        host_keys = paramiko.util.load_host_keys(os.path.expanduser('~/.ssh/known_hosts'))
        if self.hostname in host_keys:
            hostkeytype = list(host_keys[self.hostname].keys())[0]
            self.host_key = host_keys[self.hostname][hostkeytype]

    def __enter__(self):
        password = getpass.getpass('Password for %s@%s: ' % (self.username, self.hostname))
        self.transport = paramiko.Transport((self.hostname, 22))
        self.transport.connect(self.host_key, self.username, password)
        return paramiko.SFTPClient.from_transport(self.transport)

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.transport.close()
