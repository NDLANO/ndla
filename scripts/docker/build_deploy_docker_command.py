#!/usr/bin/env python3
from __future__ import print_function
import platform
import sys
import os

os_name = platform.system()

container_name, docker_image, docker_network = sys.argv[1:]
crossplatform_command_prefix = [
    "docker", "run",
    "--rm",
    "--env", "AWS_DEFAULT_REGION",
    "--env", "AWS_ACCESS_KEY_ID",
    "--env", "AWS_SECRET_ACCESS_KEY",
    "--network", docker_network,
    "--name", container_name,
    "--interactive",
    "--tty",
    "--detach",
]

crossplatform_command_postfix = [
    docker_image,
    "/opt/entry.sh", "bash"
]


def linux_ops():
    print("Building docker command for Linux...", file=sys.stderr)
    return [
        "--volume", "/var/run/docker.sock:/var/run/docker.sock:ro",
        "--volume", f"{os.environ['SSH_AUTH_SOCK']}:/ssh-agent:ro",  # On linux we can forward the ssh agent socket
        "--env", "SSH_AUTH_SOCK=/ssh-agent",
        "--volume", f"{os.environ['NDLA_HOME']}:/ndla",
        "--volume", f"{os.environ['HOME']}/.ivy2:/root/.ivy2",
        "--volume", f"{os.environ['HOME']}/.ssh:/root/.ssh"
    ]


def wsl_ops():
    print("Building docker command for WSL...", file=sys.stderr)
    return [
        "--env", "DOCKER_HOST=tcp://host.docker.internal:2375",
        # On wsl the only way to access docker is to expose the windows docker as tcp. # TODO: Test this, probably fine.
        "--volume", f"{os.environ['SSH_AUTH_SOCK']}:/ssh-agent:ro",
        # TODO: Test if forwarding ssh agent socket works on wsl. Probably not
        "--volume", f"{os.environ['HOME']}/.ivy2:/root/.ivy2"
        # TODO: Test if $HOME works as expected on wsl when mounting. Probably not
    ]


def macos_ops():
    print("Building docker command for macOS...", file=sys.stderr)
    return [
        "--volume", "/var/run/docker.sock:/var/run/docker.sock:ro",
        "--volume", f"{os.environ['HOME']}/.ssh:/root/.ssh"  # Since mac does not support forwarding ssh-agent socket, we simply mount the entire .ssh folder
        "--volume", f"{os.environ['HOME']}/.ivy2:/root/.ivy2"
    ]


def windows_ops():
    # TODO: Don't know if we want this if we support windows through WSL
    print("You are running in an unrecognized windows environment. We suggest trying WSL for this script.")
    return []


platform_ops = []

if os_name == "Linux":
    is_wsl = "microsoft" in platform.uname()[3].lower()
    if is_wsl:
        platform_ops = wsl_ops()
    else:
        platform_ops = linux_ops()
elif os_name == "Darwin":
    platform_ops = macos_ops()
elif os_name == "Windows":
    platform_ops = windows_ops()
else:
    print("Unknown os, assuming linux", file=sys.stderr)
    platform_ops = linux_ops()

full_command = crossplatform_command_prefix + platform_ops + crossplatform_command_postfix

print(" ".join(full_command))
