#!/usr/bin/env python
# coding:utf-8

import argparse
import os
import sys

import boto3
import yaml
from netaddr import IPNetwork

import aws_settings as settings

ec2 = None
aws_information = {}


def generateNextCidr(subnets):
    if not subnets:
        return settings.default_subnet_cidr
    ip_networks = [IPNetwork(subnet.cidr_block) for subnet in subnets]
    return str(sorted(ip_networks, reverse=True)[0].next().cidr)


def create_subnet(env_name):
    vpc = ec2.Vpc(settings.aws_vpc_id)
    subnet = vpc.create_subnet(CidrBlock=generateNextCidr(list(vpc.subnets.all())))
    subnet.create_tags(Tags=settings.tags('', env_name))
    aws_information.update({settings.subnet: subnet.subnet_id})
    print('Created subnet:')
    print('{}\n\n').format(subnet_output(subnet))


def subnet_output(subnet):
    return 'id:{}, cidr:{}, vpc_id:{}, state:{}, tags:{}'.format(subnet.subnet_id, subnet.cidr_block, subnet.vpc_id,
                                                                 subnet.state, subnet.tags)


def validate_subnet(env_name):
    subnet_id = aws_information.get(settings.subnet)
    if subnet_id is None:
        print('No subnet_id stored in config file. Creating a new one.')
        create_subnet(env_name)
    else:
        print('Found subnet_id {} in config file. Validating...').format(subnet_id)
        subnet = ec2.Subnet(subnet_id)
        if subnet.vpc_id != settings.aws_vpc_id:
            raise ValueError(
                'The vpc connected to subnet {} is {}, and not the expected {}'.format(subnet_id, subnet.vpc_id,
                                                                                       settings.aws_vpc_id))
        if subnet.state != 'available':
            raise SystemError('The subnet {} is not available. Status is {}'.format(subnet_id, subnet.state))
        print('Subnet validated OK:')
        print('{}\n\n').format(subnet_output(subnet))


def validate_vpc():
    print('Validating vpc_id {}...').format(settings.aws_vpc_id)
    vpc = ec2.Vpc(settings.aws_vpc_id)
    if vpc.state != 'available':
        raise ValueError(
            'The vpc {} is not available. Status is {}'.format(settings.aws_vpc_id))
    print('Vpc validated OK:')
    print('id:{}, cidr:{}, state:{}, tags:{}\n').format(vpc.vpc_id, vpc.cidr_block, vpc.state, vpc.tags)


def verify_environment(env_name):
    global ec2
    settings.validate_environment()
    ec2 = boto3.resource('ec2')

    print('Verifying environment: {}').format(env_name)

    read_configuration(env_name)

    validate_vpc()
    validate_subnet(env_name)

    write_configuration(env_name)


def write_configuration(env_name):
    confpath = settings.configuration_file(env_name)
    if not os.path.exists(os.path.dirname(confpath)):
        os.makedirs(os.path.dirname(confpath))
    with open(confpath, 'w') as ymlfile:
        ymlfile.write(yaml.dump(aws_information, default_flow_style=False))
    print('Wrote configuration file to: {}\n').format(confpath)


def read_configuration(env_name):
    confpath = settings.configuration_file(env_name)
    if os.path.exists(confpath):
        with open(confpath, 'r') as ymlfile:
            aws_information.update(yaml.load(ymlfile))
        print('Found configuration file at: {}\n').format(confpath)
    else:
        print('No configuration file found at: {}.\nCreating a new environment.\n').format(confpath)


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


def main(args):
    # if '--complete' in args:
    #     print ' '.join(autocomplete.Autocompleter().complete(args[1:]))
    # else:
    verify_environment(parse_args(args[1:]))


if __name__ == '__main__':
    main(sys.argv[1:])
