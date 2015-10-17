#!/usr/bin/env python
# coding:utf-8

import argparse
import collections
import os
import sys

import boto3
import yaml
from netaddr import IPNetwork

import aws_settings as settings

ec2 = None
vpc = None
public_subnet = None
private_subnet = None
aws_information = {}


# Tatt fra http://stackoverflow.com/questions/3232943/update-value-of-a-nested-dictionary-of-varying-depth
def deep_update(source, overrides):
    """Update a nested dictionary or similar mapping.

    Modify ``source`` in place.
    """
    for key, value in overrides.iteritems():
        if isinstance(value, collections.Mapping) and value:
            returned = deep_update(source.get(key, {}), value)
            source[key] = returned
        else:
            source[key] = overrides[key]
    return source


def find_id_in_config_file(*keys):
    def get_value_from_config(config_dict, *inner_keys):
        temp_value = config_dict.get(inner_keys[0])
        if len(inner_keys) == 1 or temp_value is None:
            return temp_value
        else:
            return get_value_from_config(temp_value, *inner_keys[1:])

    id_value = get_value_from_config(aws_information, *keys)
    if not id_value:
        print('No {} found in config file. Creating a new one.'.format('.'.join(map(str, keys))))
    else:
        print('Found {} stored in config file, with value {}. Validating...'.format('.'.join(map(str, keys)), id_value))
    return id_value


def check_vpc_id(resource_type, resource):
    if resource.vpc_id != settings.aws_vpc_id:
        raise ValueError(
            'The vpc connected to {} {} is {}, and not the expected {}'.format(resource_type, resource,
                                                                               resource.vpc_id,
                                                                               settings.aws_vpc_id))


def check_subnet_id(resource_type, resource, subnet):
    if resource.subnet_id != subnet.subnet_id:
        raise ValueError(
            'The subnet connected to {} {} is {}, and not the expected {}'.format(resource_type, resource,
                                                                                  resource.subnet_id,
                                                                                  subnet.subnet_id))


def check_existance(resource_type, resource, resource_id):
    if resource is None:
        raise ValueError('The {} {} could not be found in aws.'.format(resource_type, resource_id))


def create_secgroup(env_name, instance_name, ip_permission_tuples_list):
    new_security_group = vpc.create_security_group(GroupName=settings.instance_string(instance_name, env_name),
                                                   Description=settings.instance_string(instance_name, env_name))
    new_security_group.authorize_ingress(
        IpPermissions=settings.create_ip_permissions(ip_permission_tuples_list))
    new_security_group.create_tags(Tags=settings.tags(instance_name, env_name))
    deep_update(aws_information,
                {instance_name: {settings.EC2: {settings.SECURITY_GROUP: new_security_group.id}}})
    print 'Created security_group for {}:'.format(instance_name)
    print '{}\n\n'.format(security_group_output(new_security_group))
    return new_security_group


def validate_secgroup(resource_type, secgroup_id, expected_ip_permissions):
    secgroup = ec2.SecurityGroup(secgroup_id)
    check_existance(resource_type, secgroup, secgroup_id)
    check_vpc_id(resource_type, secgroup)
    if secgroup.ip_permissions != settings.create_ip_permissions(expected_ip_permissions):
        raise ValueError(
            'The ip_permissions of {} {} is {}, and not the expected {}'.format(resource_type, secgroup,
                                                                                secgroup.ip_permissions,
                                                                                settings.create_ip_permissions(
                                                                                    expected_ip_permissions)))
    print '{} validated OK:'.format(resource_type)
    print '{}\n\n'.format(security_group_output(secgroup))
    return secgroup


def security_group_output(security_group_instance):
    return 'id:{}, group_name:{}, description:{}, vpc_id:{}, outbound_permissions:{}, inbound_permissions:{}, tags:{}, '.format(
        security_group_instance.id, security_group_instance.group_name, security_group_instance.description,
        security_group_instance.vpc_id,
        security_group_instance.ip_permissions_egress, security_group_instance.ip_permissions,
        security_group_instance.tags)


def create_ec2_server(subnet, env_name, secgroup_id, instance_name):
    with open(os.path.join(os.path.dirname(__file__), "./cloudinit.sh"), "r") as myfile:
        user_data = myfile.read()
    (new_ec2,) = subnet.create_instances(ImageId=settings.ec2_image_id, MinCount=1, MaxCount=1,
                                         KeyName=settings.ec2_key_pair_name,
                                         SecurityGroupIds=[secgroup_id],
                                         UserData=user_data,
                                         InstanceType=settings.ec2_instance_type,
                                         )
    new_ec2.create_tags(Tags=settings.tags(instance_name, env_name))
    new_ec2.wait_until_running()
    deep_update(aws_information,
                {instance_name: {settings.EC2: {settings.EC2_ID: new_ec2.id}}})
    print 'Created ec2 for {}:'.format(instance_name)
    print '{}\n\n'.format(ec2_output(new_ec2))


def validate_ec2_server(subnet, resource_type, env_name, instance_name, ec2_server_id, ec2_server_secgroup_id):
    ec2_server = ec2.Instance(ec2_server_id)
    check_existance(resource_type, ec2_server, ec2_server_id)
    if not ec2_server.vpc:
        raise ValueError(
            'The {} {} has no vpc attached.'.format(resource_type, ec2_server))
    check_vpc_id(resource_type, ec2_server)
    check_subnet_id(resource_type, ec2_server, subnet)
    if ec2_server.state != settings.running_state:
        raise ValueError(
            'The {} {} is not running. Status is {}'.format(resource_type, ec2_server, ec2_server.state))
    if ec2_server.image_id != settings.ec2_image_id:
        raise ValueError(
            'The image_id of {} {} is {}, and not the expected {}'.format(resource_type, ec2_server,
                                                                          ec2_server.image_id,
                                                                          settings.ec2_image_id))
    if ec2_server.instance_type != settings.ec2_instance_type:
        raise ValueError(
            'The instance_type of {} {} is {}, and not the expected {}'.format(resource_type, ec2_server,
                                                                               ec2_server.instance_type,
                                                                               settings.ec2_instance_type))
    expected_security_groups = settings.generate_security_group_list(ec2_server_secgroup_id,
                                                                     instance_name, env_name)
    if ec2_server.security_groups != expected_security_groups:
        raise ValueError(
            'The security_group of {} {} is {}, and not the expected {}'.format(resource_type, ec2_server,
                                                                                ec2_server.security_groups,
                                                                                expected_security_groups))
    if ec2_server.key_name != settings.ec2_key_pair_name:
        raise ValueError(
            'The key_name of {} {} is {}, and not the expected {}'.format(resource_type, ec2_server,
                                                                          ec2_server.key_name,
                                                                          settings.ec2_key_pair_name))
    print '{} validated OK:'.format(resource_type)
    print '{}\n\n'.format(ec2_output(ec2_server))


def ec2_output(ec2_instance):
    return 'id:{}, private_ip_address:{}, public_ip_address:{}, image_id:{}, vpc_id:{}, ' \
           'subnet_id:{}, security_groups:{}, instance_type:{}, key_name:{}, state:{}, launch_time:{}, ' \
           'tags:{}'.format(ec2_instance.id, ec2_instance.private_ip_address, ec2_instance.public_ip_address,
                            ec2_instance.image_id, ec2_instance.vpc_id, ec2_instance.subnet_id,
                            ec2_instance.security_groups, ec2_instance.instance_type, ec2_instance.key_name,
                            ec2_instance.state, ec2_instance.launch_time, ec2_instance.tags)


def validate_subnet(env_name):
    def create_subnet(subnet_type, associated_route_table):
        new_subnet = vpc.create_subnet(CidrBlock=generate_next_cidr(list(vpc.subnets.all())))
        new_subnet.create_tags(Tags=settings.tags(subnet_type, env_name))

        if subnet_type == settings.PUBLIC:
            new_subnet.meta.client.modify_subnet_attribute(SubnetId=new_subnet.id, MapPublicIpOnLaunch={"Value": True})

        route_table = ec2.RouteTable(associated_route_table)
        route_table.associate_with_subnet(SubnetId=new_subnet.subnet_id)

        deep_update(aws_information, {settings.subnet_type(subnet_type): new_subnet.subnet_id})
        print('Created subnet:')
        print '{}\n\n'.format(subnet_output(new_subnet))
        return new_subnet

    def generate_next_cidr(subnets):
        if not subnets:
            return settings.default_subnet_cidr
        ip_networks = [IPNetwork(subnet_inst.cidr_block) for subnet_inst in subnets]
        return str(sorted(ip_networks, reverse=True)[0].next().cidr)

    def subnet_output(subnet_info):
        return 'id:{}, cidr:{}, vpc_id:{}, state:{}, tags:{}'.format(subnet_info.subnet_id, subnet_info.cidr_block,
                                                                     subnet_info.vpc_id,
                                                                     subnet_info.state, subnet_info.tags)

    def validate(subnet_id, associated_routing_table, subnet_type):
        if subnet_id is None:
            return create_subnet(subnet_type, associated_routing_table)
        else:
            subnet = ec2.Subnet(subnet_id)
            check_existance('subnet', subnet, subnet_id)
            check_vpc_id('subnet', subnet)
            if subnet.state != 'available':
                raise SystemError('The subnet {} is not available. Status is {}'.format(subnet, subnet.state))
            print('Subnet validated OK:')
            print '{}\n\n'.format(subnet_output(subnet))
            return subnet

    global private_subnet, public_subnet

    private_subnet_id = find_id_in_config_file(settings.subnet_type(settings.PRIVATE))
    private_subnet = validate(private_subnet_id, settings.aws_route_table_private, settings.PRIVATE)

    public_subnet_id = find_id_in_config_file(settings.subnet_type(settings.PUBLIC))
    public_subnet = validate(public_subnet_id, settings.aws_route_table_public, settings.PUBLIC)


def validate_vpc():
    print 'Validating vpc_id {}...'.format(settings.aws_vpc_id)
    global vpc
    vpc = ec2.Vpc(settings.aws_vpc_id)

    if not vpc:
        raise EnvironmentError('The vpc {} could not be found.'.format(settings.aws_vpc_id))
    check_existance('vpc', vpc, settings.aws_vpc_id)
    if vpc.state != 'available':
        raise ValueError(
            'The vpc {} is not available. Status is {}'.format(settings.aws_vpc_id))
    internet_gateways = list(vpc.internet_gateways.all())
    if not internet_gateways:
        raise EnvironmentError('The vpc {} does not have an internet gateway'.format(settings.aws_vpc_id))

    route_tables = list(vpc.route_tables.all())
    public_found = False
    private_found = False
    for route_table in route_tables:
        if settings.aws_route_table_public == route_table.id:
            public_found = True
        if settings.aws_route_table_private == route_table.id:
            private_found = True

    if not public_found:
        raise EnvironmentError('The public route table {} could not be found.'.format(settings.aws_route_table_public))

    if not private_found:
        raise EnvironmentError('The private route table {} could not be found.'.format(settings.aws_route_table_private))

    print('Vpc validated OK:')
    print 'id:{}, cidr:{}, state:{}, tags:{}'.format(vpc.vpc_id, vpc.cidr_block, vpc.state, vpc.tags)
    for internet_gateway in internet_gateways:
        print 'internet_gateway_id:{}, internet_gateway_tags:{}\n'.format(internet_gateway.internet_gateway_id,
                                                                          internet_gateway.tags)


def validate_proxy_server(subnet, env_name):
    proxy_server_secgroup_id = find_id_in_config_file(settings.PROXY_SERVER, settings.EC2, settings.SECURITY_GROUP)
    if proxy_server_secgroup_id is None:
        proxy_server_secgroup = create_secgroup(env_name, settings.PROXY_SERVER, settings.proxy_server_access)
    else:
        proxy_server_secgroup = validate_secgroup('proxy_server_security_group', proxy_server_secgroup_id,
                                                  settings.proxy_server_access)

    proxy_server_ec2_id = find_id_in_config_file(settings.PROXY_SERVER, settings.EC2, settings.EC2_ID)
    if proxy_server_ec2_id is None:
        create_ec2_server(subnet, env_name, proxy_server_secgroup.id, settings.PROXY_SERVER)
    else:
        validate_ec2_server(subnet, 'proxy_server_ec2', env_name, settings.PROXY_SERVER, proxy_server_ec2_id,
                            proxy_server_secgroup_id)


def validate_api_server(subnet, env_name):
    api_server_secgroup_id = find_id_in_config_file(settings.API_SERVER, settings.EC2, settings.SECURITY_GROUP)
    proxy_server_secgroup_id = find_id_in_config_file(settings.PROXY_SERVER, settings.EC2, settings.SECURITY_GROUP)
    # Depends on succesful validation of proxy_server ahead of this
    if api_server_secgroup_id is None:
        api_server_secgroup = create_secgroup(env_name, settings.API_SERVER,
                                              settings.generate_api_server_access(proxy_server_secgroup_id))
    else:
        api_server_secgroup = validate_secgroup('api_server_security_group', api_server_secgroup_id,
                                                settings.generate_api_server_access(proxy_server_secgroup_id))
    api_server_ec2_id = find_id_in_config_file(settings.API_SERVER, settings.EC2, settings.EC2_ID)
    if api_server_ec2_id is None:
        create_ec2_server(subnet, env_name, api_server_secgroup.id, settings.API_SERVER)
    else:
        validate_ec2_server(subnet, 'api_server_ec2', env_name, settings.API_SERVER, api_server_ec2_id, api_server_secgroup_id)


def validate_image_bucket(env_name):
    def create_s3_bucket():
        bucket = s3.Bucket(settings.bucket_string(env_name))
        bucket.create(CreateBucketConfiguration={'LocationConstraint': settings.aws_default_region},
                      GrantFullControl='id={}'.format(settings.aws_canonical_user_account_id))
        bucket.Tagging().put(Tagging={'TagSet': settings.tags('images', env_name)})
        bucket.wait_until_exists()
        deep_update(aws_information, {settings.IMAGE_STORAGE: bucket.name})
        print 'Created image bucket'
        print '{}\n\n'.format(image_bucket_output(bucket))

    def image_bucket_output(bucket_instance):
        return 'name:{}, location:{}, creation_date:{}, acls:{}, tags:{}'.format(bucket_instance.name,
                                                                                 get_bucket_location(bucket_instance),
                                                                                 bucket_instance.creation_date,
                                                                                 bucket_instance.Acl().grants,
                                                                                 bucket_instance.Tagging().tag_set)

    def validate_s3_bucket():
        bucket = s3.Bucket(settings.bucket_string(env_name))
        check_existance('image_bucket', bucket, settings.bucket_string(env_name))
        if bucket.Acl().grants != settings.s3_access:
            raise ValueError(
                'The acls of image_bucket {} is {}, and not the expected {}'.format(bucket.name, bucket.Acl().grants,
                                                                                    settings.s3_access))
        if get_bucket_location(bucket) != settings.aws_default_region:
            raise ValueError(
                'The location of image_bucket {} is {}, and not the expected {}'.format(bucket.name,
                                                                                        get_bucket_location(bucket),
                                                                                        settings.aws_default_region))
        print 'image_bucket validated OK:'
        print '{}\n\n'.format(image_bucket_output(bucket))

    def get_bucket_location(bucket):
        return boto3.client('s3').get_bucket_location(Bucket=bucket.name).get('LocationConstraint')

    s3 = boto3.resource('s3', region_name=settings.aws_default_region)

    s3_bucket_id = find_id_in_config_file(settings.IMAGE_STORAGE)
    if s3_bucket_id is None:
        create_s3_bucket()
    else:
        validate_s3_bucket()


def verify_environment(env_name):
    def write_configuration():
        confpath = settings.configuration_file(env_name)
        if not os.path.exists(os.path.dirname(confpath)):
            os.makedirs(os.path.dirname(confpath))
        with open(confpath, 'w') as ymlfile:
            ymlfile.write("# This is aws-information for the {} environment\n".format(env_name))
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
    validate_proxy_server(public_subnet, env_name)
    validate_api_server(private_subnet, env_name)
    validate_image_bucket(env_name)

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
