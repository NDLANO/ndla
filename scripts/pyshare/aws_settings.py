# coding=utf-8
"""
General settings for the amazon-environment of NDLA
"""

import os

# Config-file constants
subnet = 'subnet_id'
proxy_server = 'proxy_server'
ec2 = 'ec2'
ec2_id = 'ec2_id'
security_group = 'security_group_id'

def validate_environment():
    """Validates that necessary environment variables are set"""
    for variable in ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'NDLA_DEPLOY']:
        if (not variable in os.environ):
            raise EnvironmentError('You have to set the environment variable: {}'.format(variable))
    os.environ['AWS_DEFAULT_REGION'] = "eu-central-1"
    print("Using region {}\n").format(os.environ.get('AWS_DEFAULT_REGION'))


ndla_deploy_home = os.environ.get('NDLA_DEPLOY')


def configuration_file(env_name):
    return '{}/environments/{}/amazon/aws-information.yml'.format(ndla_deploy_home, env_name)


def tags(instance_name, env_name):
    return [{'Key': 'Customer', 'Value': 'NDLA'},
            {'Key': 'Environment', 'Value': env_name},
            {'Key': 'Name', 'Value': '{}{}_{}'.format(instance_name + '_' if instance_name else '', env_name, 'NDLA')}]


aws_vpc_id = 'vpc-b49f28dd'
default_subnet_cidr = '10.0.0.0/26'
