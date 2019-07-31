#!/usr/bin/env python3
from __future__ import print_function
import platform
import sys
import os
import subprocess
import shutil

os_name = platform.system()

container_name, docker_image, docker_network = sys.argv[1:]

crossplatform_command_prefix = [
    "docker", "run",
    "--rm",
    "--network", docker_network,
    "--name", container_name,
    "--interactive",
    "--tty",
    "--detach",
    "--env", "CI",
    "--env", "TRAVIS",
    "--env", "CONTINUOUS_INTEGRATION",
    "--env", "TRAVIS_COMMIT",
    "--env", "TRAVIS_PULL_REQUEST",
    "--env", "TRAVIS_PULL_REQUEST_BRANCH",
    "--env", "TRAVIS_BRANCH",
    "--env", "AWS_DEFAULT_REGION",
    "--env", "AWS_ACCESS_KEY_ID",
    "--env", "AWS_SECRET_ACCESS_KEY",
    "--env", "NDLA_ENVIRONMENT"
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

    # Since wsl doesn't support mounting from inside linux we need a local folder path
    temp_dir = "/mnt/c/Windows/Temp/ndladocker"

    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.mkdir(temp_dir)

    ssh_home = "{}/.ssh".format(os.environ['HOME'])
    ivy2_home = "{}/.ivy2".format(os.environ['HOME'])
    gnupg_home = "{}/.gnupg".format(os.environ['HOME'])

    try:
        shutil.copytree(ssh_home, os.path.join(temp_dir, "tmpSSH"))
    except FileNotFoundError:
        os.mkdir(os.path.join(temp_dir, "tmpSSH"))
    # try:
    #    shutil.copytree(ivy2_home, os.path.join(temp_dir, "tmpIVY2"))
    # except FileNotFoundError:
    #    os.mkdir(os.path.join(temp_dir, "tmpIVY2"))
    # try:
    #    shutil.copytree(gnupg_home, os.path.join(temp_dir, "tmpGNUPG"))
    # except FileNotFoundError:
    #    os.mkdir(os.path.join(temp_dir, "tmpGNUPG"))
    os.mkdir(os.path.join(temp_dir, "tmpIVY2"))
    os.mkdir(os.path.join(temp_dir, "tmpGNUPG"))

    try:
        ndlahome = subprocess.check_output(["readlink", "-f", os.environ["NDLA_HOME"]])
        ndlahome = str(ndlahome, 'utf-8').rstrip().replace("/mnt/", "/")
    except subprocess.CalledProcessError:
        print("Something went wrong when attempting to find $NDLA_HOME. Is it set to the correct directory/symlink?")
        sys.exit(1)

    temp_dir_dockerformat = temp_dir.replace("/mnt/",
                                             "/")  # Since the docker daemon isn't actually running in wsl it expects '/c/...' paths

    return [
        "--env", "DOCKER_HOST=tcp://host.docker.internal:2375",
        "--volume", "{}:/ndla".format(ndlahome),
        "--volume", "{}/tmpIVY2:/root/.ivy2".format(temp_dir_dockerformat),
        "--volume", "{}/tmpGNUPG:/tmp/.gnupg".format(temp_dir_dockerformat),
        "--volume", "{}/tmpSSH:/tmp/.ssh".format(temp_dir_dockerformat)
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
    print("You are running in an unsupported windows environment. We suggest trying WSL for this script.")
    sys.exit(1)
else:
    print("Unknown os, assuming linux", file=sys.stderr)
    platform_ops = linux_ops()

full_command = crossplatform_command_prefix + platform_ops + crossplatform_command_postfix

print(" ".join(full_command))
