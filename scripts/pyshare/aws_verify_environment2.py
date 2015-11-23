#!/usr/bin/env python
# coding:utf-8

import argparse
import os
import shlex
from subprocess import call

import sys

default_subnet_cidr = '10.0.0.0/26'


def configuration_dir(env_name):
    ndla_deploy_home = os.environ.get('NDLA_DEPLOY')
    return '{}/environments/{}/terraform/'.format(ndla_deploy_home, env_name)


def verify_environment(env_name):
    def validate_environment():
        """Validates that necessary environment variables are set"""
        for variable in ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'NDLA_DEPLOY']:
            if variable not in os.environ:
                raise EnvironmentError('You have to set the environment variable: {}'.format(variable))

    validate_environment()

    tfstate_path = "{}terraform.tfstate".format(configuration_dir(env_name))
    tfstate_backup_path = "{}terraform.tfstate.backup".format(configuration_dir(env_name))
    tfstate_paths = ["-state={}".format(tfstate_path), "-backup={}".format(tfstate_backup_path)]
    tf_access_vars = ["-var aws_access_key={}".format(os.environ.get('AWS_ACCESS_KEY_ID')),
                      "-var aws_secret_key={}".format(
                          os.environ.get('AWS_SECRET_ACCESS_KEY'))]
    tf_subnet_cidrs = ["-var aws_public_subnet_cidr_block={}".format('10.0.200.0/26'),
                       "-var aws_private_subnet_cidr_block={}".format('10.0.200.64/26'),
                       "-var aws_management_subnet_cidr_block={}".format('10.0.200.128/26')]
    tf_userdata_path = ["-var userdata_path={}/scripts/pyshare/cloudinit.sh".format(os.environ.get('NDLA_DEPLOY'))]

    command = " ".join(
        ["terraform", "plan"] + tf_access_vars + tf_subnet_cidrs + tf_userdata_path + tfstate_paths + [configuration_dir(env_name)])
    call(shlex.split(command))
    command = " ".join(
        ["terraform", "destroy"] + tf_access_vars + tf_subnet_cidrs + tf_userdata_path + tfstate_paths + [configuration_dir(env_name)])
    call(shlex.split(command))
    call(["terraform", "show", tfstate_path])


def main(main_args):
    def parse_args(args):
        parser = argparse.ArgumentParser(
            prog="ndla aws-verify",
            description="Script for verifying an environment on amazon",
            epilog="""Examples:
            $ {prog} <env> # Verify that all components in the environment <env> are running, create non-existing components, and start non-running components.
            """.format(prog="ndla aws-verify"),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('env', help='The environment to verify')
        env = parser.parse_args(args).env
        return env

    verify_environment(parse_args(main_args[1:]))


if __name__ == '__main__':
    main(sys.argv[1:])
