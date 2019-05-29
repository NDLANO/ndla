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
        # On linux we can forward the ssh agent socket
        "--volume", "{}:/ssh-agent:ro".format(os.environ['SSH_AUTH_SOCK']),
        "--env", "SSH_AUTH_SOCK=/ssh-agent",
        "--volume", "{}:/ndla".format(os.environ['NDLA_HOME']),
        "--volume", "{}/.ivy2:/root/.ivy2".format(os.environ['HOME']),
        "--volume", "{}/.ssh:/tmp/.ssh".format(os.environ['HOME']),
        "--volume", "{}/.gnupg:/tmp/.gnupg".format(os.environ['HOME'])
    ]


def wsl_ops():
    print("Building docker command for WSL...", file=sys.stderr)
    return [
        "--env", "DOCKER_HOST=tcp://host.docker.internal:2375",
        # On wsl the only way to access docker is to expose the windows docker as tcp. # TODO: Test this, probably fine.
        "--volume", "{}:/ssh-agent:ro".format(os.environ['SSH_AUTH_SOCK']),
        # TODO: Test if forwarding ssh agent socket works on wsl. Probably not
        "--volume", "{}/.ivy2:/root/.ivy2".format(os.environ['HOME']),
        # TODO: Test if $HOME works as expected on wsl when mounting. Probably not
        "--volume", "{}/.gnupg:/tmp/.gnupg".format(os.environ['HOME']),
        "--volume", "{}/.ssh:/tmp/.ssh".format(os.environ['HOME'])
    ]


def macos_ops():
    print("Building docker command for macOS...", file=sys.stderr)
    return [
        "--volume", "/var/run/docker.sock:/var/run/docker.sock",
        "--volume", "{}/.ivy2:/root/.ivy2".format(os.environ['HOME']),
        "--volume", "{}:/ndla".format(os.environ['NDLA_HOME']),
        # Mounting entire config folders since mac doesn't support mounting sockets.
        "--volume", "{}/.ssh:/tmp/.ssh".format(os.environ['HOME']),
        "--volume", "{}/.gnupg:/tmp/.gnupg".format(os.environ['HOME'])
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
