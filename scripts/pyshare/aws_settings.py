# coding=utf-8
"""
General settings for the amazon-environment of NDLA
"""

import os

# Config-file constants
SUBNET = 'subnet_id'
PROXY_SERVER = 'proxy_server'
EC2 = 'ec2'
EC2_ID = 'ec2_id'
SECURITY_GROUP = 'security_group_id'


def validate_environment():
    """Validates that necessary environment variables are set"""
    for variable in ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'NDLA_DEPLOY']:
        if variable not in os.environ:
            raise EnvironmentError('You have to set the environment variable: {}'.format(variable))
    os.environ['AWS_DEFAULT_REGION'] = "eu-central-1"
    print "Using region {}\n".format(os.environ.get('AWS_DEFAULT_REGION'))


ndla_deploy_home = os.environ.get('NDLA_DEPLOY')


def configuration_file(env_name):
    return '{}/environments/{}/amazon/aws-information.yml'.format(ndla_deploy_home, env_name)


def tags(instance_name, env_name):
    return [{'Key': 'Customer', 'Value': 'NDLA'},
            {'Key': 'Environment', 'Value': env_name},
            {'Key': 'Name', 'Value': instance_string(instance_name, env_name)}]


def environment_string(env_name):
    return '{}_{}'.format(env_name, 'NDLA')


def instance_string(instance_name, env_name):
    return '{}{}'.format(instance_name + '_' if instance_name else '', environment_string(env_name))


def create_ip_permission(protocol, iprange):
    protocols = {'http': 'tcp'}
    ports = {'http': 80}
    cidrs = {'all': '0.0.0.0/0'}
    return {
        u'IpProtocol': protocols.get(protocol),
        u'FromPort': ports.get(protocol),
        u'ToPort': ports.get(protocol),
        u'IpRanges': [
            {
                u'CidrIp': cidrs.get(iprange)
            },
        ],
        u'PrefixListIds': [],
        u'UserIdGroupPairs': []
    }


default_subnet_cidr = '10.0.0.0/26'
proxy_server_access = ('http', 'all')
aws_vpc_id = 'vpc-b49f28dd'
ec2_image_id = 'ami-accff2b1'
ec2_key_pair_name = 'NDLA'
ec2_instance_type = 't2.micro'
