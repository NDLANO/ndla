# coding=utf-8
"""
General settings for the amazon-environment of NDLA
"""

import os

# Config-file constants
PRIVATE = 'private'
PUBLIC = 'public'
SUBNET = 'subnet_id'
PROXY_SERVER = 'proxy-server'
API_SERVER = 'api-server'
EC2 = 'ec2'
EC2_ID = 'ec2_id'
SECURITY_GROUP = 'security-group_id'
IMAGE_STORAGE = 'image-bucket_id'

aws_vpc_id = 'vpc-b49f28dd'
aws_canonical_user_account_id = 'f0a67bfac4f523807a1e6682091d43eaa49adef147f9d80efb7033aa6bbfe62a'
aws_user_account_id = '910073758480'
aws_default_region = "eu-central-1"
ec2_key_pair_name = 'NDLA'
ec2_image_id = 'ami-accff2b1'
ec2_instance_type = 't2.micro'
default_subnet_cidr = '10.0.0.0/26'
aws_jumpserver_secgroup_id = 'sg-a7d0b7ce'
aws_jumpserver_ec2_id = 'i-4b5d8bf7'
aws_route_table_public = 'rtb-8dc443e4'
aws_route_table_private = 'rtb-0854d061'


def validate_environment():
    """Validates that necessary environment variables are set"""
    for variable in ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'NDLA_DEPLOY']:
        if variable not in os.environ:
            raise EnvironmentError('You have to set the environment variable: {}'.format(variable))
    os.environ['AWS_DEFAULT_REGION'] = aws_default_region
    print "Using region {}\n".format(aws_default_region)


ndla_deploy_home = os.environ.get('NDLA_DEPLOY')


def configuration_file(env_name):
    return '{}/environments/{}/amazon/aws-information.yml'.format(ndla_deploy_home, env_name)


def tags(instance_name, env_name):
    return [{'Key': 'Customer', 'Value': 'NDLA'},
            {'Key': 'Environment', 'Value': env_name},
            {'Key': 'Name', 'Value': instance_string(instance_name, env_name)}]


def environment_string(env_name):
    return '{}.{}'.format(env_name, 'ndla')


def instance_string(instance_name, env_name):
    return '{}{}'.format(instance_name + '.' if instance_name else '', environment_string(env_name))


def bucket_string(env_name):
    return instance_string('images', env_name)

def subnet_type(permission_name):
    return '{}-{}'.format(permission_name, SUBNET)

def create_ip_permissions(ip_permission_tuples):
    def create_ip_permission(inner_protocol, inner_iprange_or_secgroup):
        protocols = {'http': 'tcp', 'ssh': 'tcp'}
        ports = {'http': 80, 'ssh': 22}
        cidrs = {'all': '0.0.0.0/0'}

        ip_ranges = []
        user_id_group_pairs = []
        if cidrs.get(inner_iprange_or_secgroup):
            ip_ranges = [
                {
                    u'CidrIp': cidrs.get(inner_iprange_or_secgroup)
                },
            ]
        else:
            user_id_group_pairs = [
                {
                    u'UserId': aws_user_account_id,
                    u'GroupId': inner_iprange_or_secgroup
                },
            ]
        return {
            u'IpProtocol': protocols.get(inner_protocol),
            u'FromPort': ports.get(inner_protocol),
            u'ToPort': ports.get(inner_protocol),
            u'IpRanges': ip_ranges,
            u'PrefixListIds': [],
            u'UserIdGroupPairs': user_id_group_pairs
        }

    return [create_ip_permission(protocol, iprange_or_secgroup) for (protocol, iprange_or_secgroup) in
            ip_permission_tuples]


def generate_security_group_list(security_group_id, instance_name, env_name):
    return [{u'GroupName': instance_string(instance_name, env_name), u'GroupId': security_group_id}]


def generate_api_server_access(proxy_server_secgroup_id):
    return [('ssh', aws_jumpserver_secgroup_id), ('http', proxy_server_secgroup_id)]


proxy_server_access = [('ssh', aws_jumpserver_secgroup_id), ('http', 'all')]
s3_access = [{u'Grantee': {u'ID': aws_canonical_user_account_id}, u'Permission': 'FULL_CONTROL'}]

running_state = {u'Code': 16, u'Name': 'running'}
