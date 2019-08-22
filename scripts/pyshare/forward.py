#!/usr/bin/env python3
import argparse
import sys
import time

from .kubectl import Pods, Secrets
from .ndla_utils import warning_message, error_message, milestone_message
from .ssh_utils import PortForward


def parse_connect_string(pod_string, default_ports=(8080, 80)):
    parts = pod_string.split(':')
    ports = []
    name = None
    for part in parts:
        try:
            ports.append(int(part))
        except ValueError:
            name = part
    if not name or len(ports) > 2:
        error_message(f"Could not parse '{pod_string}', skipping...")
        return False

    if len(ports) == 0:
        warning_message(f"Ports not specified for {name}, defaulting to {default_ports[0]}:{name}:{default_ports[1]}")
        ports = default_ports

    remote_port = ports[-1]
    local_port = ports[0]

    return local_port, name, remote_port


def forward_to_pod(env, pod_string):
    parsed = parse_connect_string(pod_string)
    if not parsed:
        return None

    local_port, component_name, remote_port = parsed

    tunnel = Pods.PortForward(env, component_name, remote_port, local_port)
    tunnel.start()
    return tunnel


def forward_to_host(env, pod_string):
    parsed = parse_connect_string(pod_string)
    if not parsed:
        return None

    local_port, hostname, remote_port = parsed

    tunnel = PortForward(env, hostname, remote_port, local_port)
    tunnel.start()
    return tunnel


def forward_to_db(env, string):
    parsed = parse_connect_string(string, default_ports=(5555, 5432))

    if not parsed:
        return None

    local_port, name, _ = parsed
    cli = Secrets(env)
    database_secrets = cli.get(f"{name}-database")
    if not database_secrets:
        warning_message(f"Could not get db secrets for {name}, skipping...")
        return None

    data = database_secrets.get('data', {})
    host = data.get("META_SERVER")
    remote_port = data.get("META_PORT", "5432")
    print(f"Printing {name} database credentials for simplicity:")
    for name, value in data.items():
        print(f"\t{name}={value}")

    return forward_to_host(env, f"{local_port}:{host}:{remote_port}")


def main(main_args):
    prog = "ndla forward"
    def parse_arguments():
        parser = argparse.ArgumentParser(
            prog=prog,
            description="",
            epilog="""Examples:
    $ {prog} test -d 5555:article-api   # Open tunnel from local port 5555 to article-api's database
    $ {prog} test -c 5555:image-api:80  # Open tunnel from local port 5555 image-api pod port 80
    $ {prog} test -r 5555:some-url:80   # Open tunnel from local port 5555 some-url's port 80 from inside the cluster.
            """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("--component", "-c", action="append",
                            help="Forward port directly to a pod of a component in the format of "
                                 "<localport>:<component-name>:<remoteport> "
                                 "Can be specified multiple times.")
        parser.add_argument("--remote-host", "-r", action="append",
                            help="Forward port to a remote host in the kubernetes environment."
                                 "Specified in format of: <localport>:<remotehost>:<remoteport> "
                                 "Can be specified multiple times.")
        parser.add_argument("--database", "-d", action="append",
                            help="Forward port to the database of component in the format of "
                                 "<localport>:<component-name> "
                                 "Can be specified multiple times.")

        return parser.parse_args(main_args[1:])

    args = parse_arguments()
    tunnels = []
    for c in args.component or []:
        t = forward_to_pod(args.environment, c)
        if t:
            milestone_message(f"Tunnel {t.local_bind_port}:{t.pod_name}:{t.pod_port} in {args.environment} established")
            tunnels.append(t)

    for h in args.remote_host or []:
        t = forward_to_host(args.environment, h)
        if t:
            milestone_message(
                f"Tunnel {t.local_bind_port}:{t.remote_host}:{t.remote_port} in {args.environment} established")
            tunnels.append(t)

    for d in args.database or []:
        t = forward_to_db(args.environment, d)
        if t:
            milestone_message(
                f"Tunnel {t.local_bind_port}:{t.remote_host}:{t.remote_port} in {args.environment} established")
            tunnels.append(t)

    try:
        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        print("Closing tunnels...")

    for t in tunnels:
        t.close()
        milestone_message(f"Tunnel {t.local_bind_port}:{t.remote_host}:{t.remote_port} in {args.environment} closed...")


if __name__ == "__main__":
    main(sys.argv[1:])
