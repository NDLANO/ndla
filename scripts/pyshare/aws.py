#!/usr/bin/env python
# coding:utf-8

import argparse
import os
import random
import shlex
import string
from subprocess import call

import sys

import ndla_utils

default_subnet_cidr = '10.0.0.0/26'


def ndla_deploy_home():
    return os.environ.get('NDLA_DEPLOY')


def specification_dir():
    return '{}/environments/'.format(ndla_deploy_home())


def env_folders():
    return os.listdir('{}/environments'.format(ndla_deploy_home()))


def state_folder(env_name):
    return '{}/environments/{}/terraform/'.format(ndla_deploy_home(), env_name)


def verify_environment(command, env_name):
    def validate_environment():
        """Validates that necessary environment variables are set"""
        for variable in ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'NDLA_DEPLOY']:
            if variable not in os.environ:
                raise EnvironmentError('You have to set the environment variable: {}'.format(variable))

    validate_environment()

    conf_dir = specification_dir()
    random_password = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(15))
    tfstate_path = "{}/terraform.tfstate".format(state_folder(env_name))
    tfstate_backup_path = "{}/terraform.tfstate.backup".format(state_folder(env_name))
    tfstate_paths = ["-state={}".format(tfstate_path), "-backup={}".format(tfstate_backup_path)]
    tf_access_vars = ["-var aws_access_key={}".format(os.environ.get('AWS_ACCESS_KEY_ID')),
                      "-var aws_secret_key={}".format(os.environ.get('AWS_SECRET_ACCESS_KEY'))]
    tf_subnet_cidrs = ["-var aws_public_subnet_cidr_block={}".format('10.0.200.0/26'),
                       "-var aws_private_subnet_cidr_block={}".format('10.0.200.64/26'),
                       "-var aws_management_subnet_cidr_block={}".format('10.0.200.128/26'),
                       "-var aws_postgres-1_subnet_cidr_block={}".format('10.0.200.192/26'),
                       "-var aws_postgres-2_subnet_cidr_block={}".format('10.0.201.0/26')]
    tf_userdata_path = ["-var userdata_path={}/general_environment/cloudinit.sh".format(ndla_deploy_home())]
    tf_postgres_password = ["-var postgres_password={}".format(random_password)]

    os.chdir(conf_dir)
    command_str = " ".join(
        ["terraform",
         command] + tf_access_vars + tf_subnet_cidrs + tf_userdata_path + tfstate_paths + tf_postgres_password + [
            conf_dir])
    call(shlex.split(command_str))


def main(main_args):
    available_commands = ['plan', 'apply', 'destroy']

    def parse_args(args):
        parser = argparse.ArgumentParser(
            prog="ndla aws",
            description="Script for verifying an environment on amazon",
            epilog="""Examples:
            $ {prog} plan <env> # Verify that all services in the environment <env> are running.
            $ {prog} apply <env> # Verify that all service in the environment <env> are running, create non-existing services, and start non-running services.
            $ {prog} destroy <env> # Removes all services in the environment <env>. Has to be verified.
            """.format(prog="ndla aws-verify"),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(available_commands))
        parser.add_argument('env', help='environment')
        return parser.parse_args(args)

    if '--complete' in main_args:
        print ' '.join(ndla_utils.autocomplete(main_args[1:], {1: available_commands, 2: env_folders()}))
    else:
        args = parse_args(main_args[1:])
        if args.command not in available_commands:
            raise ValueError("Ugyldig command: {}, gyldige er: {}".format(args.command, available_commands))
        if args.env not in env_folders():
            raise ValueError("Ugyldig env: {}, gyldige er: {}".format(args.env, env_folders()))
        verify_environment(args.command, args.env)


if __name__ == '__main__':
    main(sys.argv[1:])
