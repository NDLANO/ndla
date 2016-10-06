#!/usr/bin/env python
# coding:utf-8

import argparse
import datetime
import os
import shlex
import subprocess
import re
import sys

from subprocess import call, check_output
from termcolor import colored
from zipfile import ZipFile
from sshtunnel import SSHTunnelForwarder

import ndla_settings as settings
import ndla_utils
import ssh
from database import Database
from s3 import S3

from ndla_boto3 import AWSClient


# subnet_cidrs = ["public_subnet_cidr", "private_subnet_cidr", "postgres_1_subnet_cidr", "postgres_2_subnet_cidr"]


# def general_state_path():
#     return "{}/general_environment/.terraform/terraform.tfstate".format(settings.ndla_deploy_path)
#
#

def env_folders():
    return filter(lambda x: x != "local", ndla_utils.env_folders2())


def state_path(env_name):
    return '{}/{}/.terraform/terraform.tfstate'.format(settings.environments2_path, env_name)


#
# def get_terraform_value(value, state_file):
#     try:
#         return subprocess.check_output(['terraform', 'output', "-state={}".format(state_file), value]).rstrip()
#     except subprocess.CalledProcessError:
#         return ''
#
#
# def get_max_subnet_cidr():
#     ec2 = boto3.resource('ec2')
#     vpc = ec2.Vpc(get_terraform_value('vpc_id', general_state_path()))
#     subnets = list(vpc.subnets.all())
#     ip_networks = [IPNetwork(subnet_inst.cidr_block) for subnet_inst in subnets]
#     return str(sorted(ip_networks, reverse=True)[0].cidr)
#
#
# def generate_next_cidrs(current_max_cidr, number_of_cidrs):
#     if number_of_cidrs == 0:
#         return []
#     else:
#         next_cidr = str(IPNetwork(current_max_cidr).next().cidr)
#         return [next_cidr] + generate_next_cidrs(next_cidr, number_of_cidrs - 1)


# def extract_cidrs(env_name):
#     cidrs = {}
#     for subnet in subnet_cidrs:
#         cidrs[subnet] = get_terraform_value(subnet, state_path(env_name))
#     if cidrs.values().count('') > 0:
#         new_subnets = generate_next_cidrs(get_max_subnet_cidr(), cidrs.values().count(''))
#         for subnet in subnet_cidrs:
#             if cidrs[subnet] == '':
#                 cidrs[subnet] = new_subnets.pop()
#     return cidrs


# def terraform_subnet_cidr_variables(cidrs):
#     variable_strings = []
#     for subnet in subnet_cidrs:
#         variable_strings.append("-var {}={}".format(subnet, cidrs[subnet]))
#     return variable_strings
#
#

def generate_lambda_function_zip_files():
    old_cwd = os.getcwd()

    os.chdir(settings.environments2_path + "/terraform/environment/scripts")
    with ZipFile("autoscaling_lambda_function.zip", "w") as zip:
        zip.write("autoscaling_lambda_function.py")
        zip.write("settings.py")

    with ZipFile("codedeploy_lambda_function.zip", "w") as zip:
        zip.write("codedeploy_lambda_function.py")
        zip.write("settings.py")
    os.chdir(old_cwd)


def validate_environment():
    """Validates that necessary environment variables are set"""
    for variable in ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'NDLA_DEPLOY']:
        if variable not in os.environ:
            raise EnvironmentError('You have to set the environment variable: {}'.format(variable))


def get_name_tag(tags):
    tagdict = dict(map(lambda x: (x['Key'], x['Value']), tags or []))
    return tagdict.get(u'Name')


def verify_environment(command, env_name):
    validate_environment()

    terraform_env_dir = settings.environments2_path + "/terraform/environment"
    terraform_releases_dir = settings.environments2_path + "/terraform/releases"

    random_password = ndla_utils.password_with_length(15)
    #    cidrs = extract_cidrs(env_name)

    tfstate_path = ["-state={}".format(state_path(env_name))]
    #    tf_subnet_cidrs = terraform_subnet_cidr_variables(cidrs)
    #    tf_userdata_path = ["-var userdata_path={}/general_environment/cloudinit.sh".format(settings.ndla_deploy_path)]
    #    tf_postgres_password = ["-var postgres_password={}".format(random_password)]
    tf_env_name = ["-var env_name={}".format(env_name)]
    tf_variables = ["-var timestamp=ts{}".format(datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))]
    tf_postgres_password = ["-var postgres_password={}".format(random_password)]

    if command in ["plan", "apply"]:
        generate_lambda_function_zip_files()

    # Håndtering av releases kommentert ut fordi det ikke fungerer å kombinere med allerede eksisterende bucket. Og hele rutinen må tenkes en gang til ift. hvordan vi skal håndtere remote state...
    # releases
    # release_result = ''
    # if command in ["plan", "apply"]:
    #     print(
    #     "Handling terraform release_bucket... Output is saved and printed at the bottom. Keep calm for some 15 seconds...")
    #     os.chdir(terraform_releases_dir)
    #     command_str = " ".join(["terraform", command])
    #     release_result = check_output(shlex.split(command_str))  # Capturing output to print it in the end...
    #     print("Finished handling release_bucket.")

    # environment
    AWSClient().login(env_name)  # Login after updating releases because the releases bucket is owned by main account
    os.chdir(terraform_env_dir)
    call(shlex.split("terraform get"))
    command_str = " ".join(["terraform", command] + tfstate_path + tf_env_name + tf_variables + tf_postgres_password + [terraform_env_dir])
    print "Calling command %s" % command_str
    call(shlex.split(command_str))

    # if command in ["plan", "apply"]:
    #     print(release_result.split("is called, Terraform can't guarantee this is what will execute.")[1])

    # Prepare all databases
    if command == "apply":
        prepare_databases(env_name)

    account_id = AWSClient().sts.get_caller_identity().get('Account')
    vpcs = AWSClient().ec2.describe_vpcs()
    print ("\nAccount used for env {}: {} containing the following vpc's:".format(colored(env_name, attrs=['bold']),
                                                                                  colored(account_id, 'yellow')))
    print ('\n'.join(
        '{} - (id:{})'.format(colored(get_name_tag(vpc.get(u'Tags')), 'cyan'), vpc.get(u'VpcId')) for vpc in
        vpcs.get(u'Vpcs')))


def prepare_databases(env_name):
    databases = [x for x in get_output_list(env_name) if "postgres" in x]
    for database in databases:
        db_details = extract_db_details(database)
        user_password = ndla_utils.password_with_length(15)
        jump_server = ssh.get_public_ip_for_component(env_name, "jumpserver")

        with SSHTunnelForwarder(jump_server, ssh_username="ndla", remote_bind_address=(db_details["host"], db_details["port"])) as tunnel:
            database = Database(tunnel.local_bind_host, tunnel.local_bind_port, db_details["database"], db_details["user"], db_details["password"])
            user_created = database.create_schema_and_user_if_not_existing(db_details["schema"], user_password)

        if user_created:
            db_details["user"] = db_details["schema"]
            db_details["password"] = user_password
            S3(env_name, "secrets.ndla").upload_as_json(db_details)


def extract_db_details(line):
    match = re.match("(.*)-postgres = (.*)/(.*)/(.*):(\d+)/(.*)", line)
    if not match:
        raise Exception("Not able to extract db-information from input")

    return {"schema": match.group(1).replace("-", "_"),
            "user": match.group(2),
            "password": match.group(3),
            "host": match.group(4),
            "port": int(match.group(5)),
            "database": match.group(6)}


def get_output(variable, env_name):
    path = state_path(env_name)
    try:
        return subprocess.check_output(['terraform', 'output', "-state={}".format(path), variable]).rstrip()
    except subprocess.CalledProcessError:
        return colored('ERROR - Could not read {} from environment {}. (statefile={})'.format(variable, env_name, path),
                       'red')


def get_output_list(env_name):
    path = state_path(env_name)
    try:
        output = subprocess.check_output(['terraform', 'output', "-state={}".format(path)]).rstrip()
        return output.split('\n')
    except subprocess.CalledProcessError:
        return colored('ERROR - Could not read outputs from environment {}. (statefile={})'.format(env_name, path), 'red')


def print_variables(env_name):
    validate_environment()


    # print """
    # # DB-Users
    # DB-Users={}
    #
    # # IP-adresses
    # Exposed (proxy) server={proxyserver_ip_public}, (internal:{proxyserver_ip_internal})
    # DNS_SERVER=10.0.0.2
    # API-server={apiserver_ip}
    #
    # """.format(s3_bucketname=get_output("s3_bucketname", env_name),
    #            proxyserver_ip_public=get_output("proxyserver_ip_public", env_name),
    #            proxyserver_ip_internal=get_output("proxyserver_ip_internal", env_name),
    #            apiserver_ip=get_output("apiserver_ip", env_name),
    #            postgres_name=get_output("postgres_name", env_name),
    #            postgres_endpoint=get_output("postgres_endpoint", env_name),
    #            postgres_user=get_output("postgres_user", env_name),
    #            postgres_password=get_output("postgres_password", env_name),
    #            elastic_endpoint=get_output("elasticsearch_endpoint", env_name))


def main(main_args):
    available_commands = ['plan', 'apply', 'refresh', 'destroy', 'print_variables']
    env = env_folders()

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
        print ' '.join(ndla_utils.autocomplete(main_args[1:], {1: available_commands, 2: env}))
    else:
        args = parse_args(main_args[1:])
        if args.command not in available_commands:
            raise ValueError("Ugyldig command: {}, gyldige er: {}".format(args.command, available_commands))
        if args.env not in env:
            raise ValueError("Ugyldig env: {}, gyldige er: {}".format(args.env, env))

        if args.command == 'print_variables':
            print_variables(args.env)
        else:
            verify_environment(args.command, args.env)


if __name__ == '__main__':
    main(sys.argv[1:])
