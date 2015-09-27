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


def find_id_in_config_file(id_type, *keys):
    def get_value_from_config(config_dict, *inner_keys):
        if len(inner_keys) == 1:
            return config_dict.get(inner_keys[0])
        else:
            return get_value_from_config(config_dict.get(inner_keys[0]), *inner_keys[1:])

    id_value = get_value_from_config(aws_information, *keys)
    if not id_value:
        print('No {} found in config file. Creating a new one.'.format(id_type))
    else:
        print('Found {} {} stored in config file. Validating...'.format(id_type, id_value))
    return id_value


def check_vpc_id(resource_type, resource):
    if resource.vpc_id != settings.aws_vpc_id:
        raise ValueError(
            'The vpc connected to {} {} is {}, and not the expected {}'.format(resource_type, resource,
                                                                               resource.vpc_id,
                                                                               settings.aws_vpc_id))


def check_subnet_id(resource_type, resource):
    if resource.subnet_id != aws_information.get(settings.subnet):
        raise ValueError(
            'The subnet connected to {} {} is {}, and not the expected {}'.format(resource_type, resource,
                                                                                  resource.subnet_id,
                                                                                  aws_information.get(
                                                                                      settings.subnet)))


def validate_subnet(env_name):
    def create_subnet():
        vpc = ec2.Vpc(settings.aws_vpc_id)
        subnet = vpc.create_subnet(CidrBlock=generate_next_cidr(list(vpc.subnets.all())))
        subnet.create_tags(Tags=settings.tags('', env_name))
        aws_information.update({settings.subnet: subnet.subnet_id})
        print('Created subnet:')
        print '{}\n\n'.format(subnet_output(subnet))

    def generate_next_cidr(subnets):
        if not subnets:
            return settings.default_subnet_cidr
        ip_networks = [IPNetwork(subnet.cidr_block) for subnet in subnets]
        return str(sorted(ip_networks, reverse=True)[0].next().cidr)

    def subnet_output(subnet):
        return 'id:{}, cidr:{}, vpc_id:{}, state:{}, tags:{}'.format(subnet.subnet_id, subnet.cidr_block, subnet.vpc_id,
                                                                     subnet.state, subnet.tags)

    subnet_id = find_id_in_config_file('subnet_id', settings.subnet)
    if subnet_id is None:
        create_subnet()
    else:
        subnet = ec2.Subnet(subnet_id)
        check_vpc_id('subnet', subnet)
        if subnet.state != 'available':
            raise SystemError('The subnet {} is not available. Status is {}'.format(subnet_id, subnet.state))
        print('Subnet validated OK:')
        print '{}\n\n'.format(subnet_output(subnet))


def validate_vpc():
    print 'Validating vpc_id {}...'.format(settings.aws_vpc_id)
    vpc = ec2.Vpc(settings.aws_vpc_id)

    if not vpc:
        raise EnvironmentError('The vpc {} could not be found.'.format(settings.aws_vpc_id))
    if vpc.state != 'available':
        raise ValueError(
            'The vpc {} is not available. Status is {}'.format(settings.aws_vpc_id))
    internet_gateways = list(vpc.internet_gateways.all())
    if not internet_gateways:
        raise EnvironmentError('The vpc {} does not have an internet gateway'.format(settings.aws_vpc_id))

    print('Vpc validated OK:')
    print 'id:{}, cidr:{}, state:{}, tags:{}'.format(vpc.vpc_id, vpc.cidr_block, vpc.state, vpc.tags)
    for internet_gateway in internet_gateways:
        print 'internet_gateway_id:{}, internet_gateway_tags:{}\n'.format(internet_gateway.internet_gateway_id,
                                                                          internet_gateway.tags)


def validate_proxy_server(env_name):
    def create_proxy_server_secgroup():
        pass

    def create_proxy_server():
        pass

    proxy_server_secgroup_id = find_id_in_config_file('proxy_server_secgroup',
                                                      settings.proxy_server, settings.ec2, settings.security_group)
    if proxy_server_secgroup_id is None:
        create_proxy_server_secgroup()
    else:
        pass

    proxy_server_ec2_id = find_id_in_config_file('proxy_server_ec2',
                                                 settings.proxy_server, settings.ec2, settings.ec2_id)
    if proxy_server_ec2_id is None:
        create_proxy_server()
    else:
        proxy_ec2 = ec2.Instance(proxy_server_ec2_id)
        check_vpc_id('proxy_server_ec2', proxy_ec2)
        check_subnet_id('proxy_server_ec2', proxy_ec2)


def validate_api_server(env_name):
    raise SystemError("Not implemented")


def verify_environment(env_name):
    def write_configuration():
        confpath = settings.configuration_file(env_name)
        if not os.path.exists(os.path.dirname(confpath)):
            os.makedirs(os.path.dirname(confpath))
        with open(confpath, 'w') as ymlfile:
            ymlfile.write(yaml.dump(aws_information, default_flow_style=False))
        print 'Wrote configuration file to: {}\n'.format(confpath)

    def read_configuration():
        confpath = settings.configuration_file(env_name)
        if os.path.exists(confpath):
            with open(confpath, 'r') as ymlfile:
                aws_information.update(yaml.load(ymlfile))
            print 'Found configuration file at: {}\n'.format(confpath)
        else:
            print 'No configuration file found at: {}.\nCreating a new environment.\n'.format(confpath)

    global ec2
    settings.validate_environment()
    ec2 = boto3.resource('ec2')

    print 'Verifying environment: {}'.format(env_name)

    read_configuration()

    validate_vpc()
    validate_subnet(env_name)
    validate_proxy_server(env_name)
    validate_api_server(env_name)

    write_configuration()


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

    # if '--complete' in args:
    #     print ' '.join(autocomplete.Autocompleter().complete(args[1:]))
    # else:
    verify_environment(parse_args(main_args[1:]))


if __name__ == '__main__':
    main(sys.argv[1:])
