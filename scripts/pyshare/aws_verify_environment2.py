#!/usr/bin/env python
# coding:utf-8

import argparse
import os
from subprocess import call

import sys

ec2 = None
vpc = None
public_subnet = None
private_subnet = None
aws_information = {}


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

    call(["terraform", "plan", "-state={}".format(tfstate_path), "-backup={}".format(tfstate_backup_path), configuration_dir(env_name)])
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
