#!/usr/bin/env python
# coding:utf-8

import argparse

import subprocess
import sys

import ndla_utils
import ndla_settings as settings
from termcolor import colored

JUMPSERVER = "jumpserver_ip"
NATSERVER = "natserver_ip"
PROXYSERVER = "proxyserver_ip_internal"
APISERVER = "apiserver_ip"


def env_folders():
    return filter(lambda x: x != "local", ndla_utils.env_folders())


def get_ip(server_name, env_name):
    state_path = '{}/{}/.terraform/terraform.tfstate'.format(settings.environments_path, env_name)
    try:
        return subprocess.check_output(['terraform', 'output', "-state={}".format(state_path), server_name]).rstrip()
    except subprocess.CalledProcessError:
        return colored('ERROR - Could not read {} from environment {}. (statefile={})'.format(server_name, env_name, state_path), 'red')


def generate_ssh_config(env_name):
    print """
    Innholdet i blokkene kopieres inn i din lokale '.ssh/config'-fil
    Alt i første blokk er generell konfigurasjon for samtlige miljøer for ndla i aws.
    Alt i andre blokk er spesiell konfigurasjon for miljøet {env}
    #################################################################################
    #################################################################################

    # Generelle servere for NDLA
    Host ndla-jump
    HostName {jumpserver_ip}
    User ubuntu

    Host ndla-nat
    HostName {natserver_ip}
    User ec2-user
    ProxyCommand ssh -W %h:%p ndla-jump

    #################################################################################
    #################################################################################

    # Servere i miljøet {env} for NDLA
    Host proxy-{env}
    HostName {proxyserver_ip_internal}
    User ubuntu
    ProxyCommand ssh -W %h:%p ndla-jump

    Host api-{env}
    HostName {apiserver_ip}
    User ubuntu
    ProxyCommand ssh -W %h:%p ndla-jump

    #################################################################################
    #################################################################################
    """.format(env=env_name, jumpserver_ip=get_ip(JUMPSERVER, env_name), natserver_ip=get_ip(NATSERVER, env_name),
               proxyserver_ip_internal=get_ip(PROXYSERVER, env_name), apiserver_ip=get_ip(APISERVER, env_name))


def main(main_args):

    env = env_folders()

    def parse_args(args):
        parser = argparse.ArgumentParser(
                prog="ndla sshconfig",
                description="Script for generating ssh config for environment on aws",
                epilog="""Examples:
            $ {prog} <env> # Generate ssh config for environment <env>.
            """.format(prog="ndla sshconfig"),
                formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('env', help='environment')
        return parser.parse_args(args)

    if '--complete' in main_args:
        print ' '.join(ndla_utils.autocomplete(main_args[1:], {1: env}))
    else:
        args = parse_args(main_args[1:])
        if args.env not in env:
            raise ValueError("Ugyldig env: {}, gyldige er: {}".format(args.env, env))
        generate_ssh_config(args.env)


if __name__ == '__main__':
    main(sys.argv[1:])
