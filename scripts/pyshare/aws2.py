#!/usr/bin/env python
# coding:utf-8

import argparse
import datetime
import os
import shlex
import subprocess
import sys
from fabric.contrib.console import confirm
from subprocess import call
from termcolor import colored, cprint
from zipfile import ZipFile

import ndla_settings as settings
from componentinfo import ComponentInfo
from deploy_environment import deploy
from ndla_boto3 import AWSClient
from ndla_utils import milestone_message, env_folders, autocomplete, fail_with_message, get_components_for_environment, \
    warning_message


# subnet_cidrs = ["public_subnet_cidr", "private_subnet_cidr", "postgres_1_subnet_cidr", "postgres_2_subnet_cidr"]


# def general_state_path():
#     return "{}/general_environment/.terraform/terraform.tfstate".format(settings.ndla_deploy_path)
#
#


def remote_env_folders():
    return filter(lambda x: x != "local", env_folders())


def state_path(env_name):
    return '{}/{}/.terraform/terraform.tfstate'.format(settings.environments_path, env_name)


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

    os.chdir(settings.environments_path + "/terraform/environment/scripts")
    with ZipFile("autoscaling_lambda_function.zip", "w") as zip:
        zip.write("autoscaling_lambda_function.py")
        zip.write("settings.py")

    with ZipFile("codedeploy_lambda_function.zip", "w") as zip:
        zip.write("codedeploy_lambda_function.py")
        zip.write("settings.py")
    os.chdir(old_cwd)


def make_sure_env_variables_are_set():
    """Validates that necessary environment variables are set"""
    for variable in ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'NDLA_DEPLOY']:
        if variable not in os.environ:
            raise EnvironmentError('You have to set the environment variable: {}'.format(variable))


def get_name_tag(tags):
    tagdict = dict(map(lambda x: (x['Key'], x['Value']), tags or []))
    return tagdict.get(u'Name')


def verify_environment(command, env_name, new_components):
    if env_name == settings.production_environment and command in ["apply"]:
        if not confirm("Do you really want to alter {}?".format(env_name), default=False):
            milestone_message("Aborted altering of {}".format(env_name))
            return

    make_sure_env_variables_are_set()

    AWSClient().login(env_name)  # Login must be done after doing anything with releases...

    if new_components and not command == 'apply':
        warning_message("Component list {} only applicable when calling apply! Ignoring it...".format(new_components))
        new_components = []

    if 'all' in new_components:
        new_components = get_components_for_environment(env_name)
    new_components = filter_component_list(new_components, env_name)
    tfhealth_check_ovverides = []
    if new_components:
        tfhealth_check_ovverides = [
            "-var health_check_override_map='{ " + ", ".join(map(lambda x: x + ' = "EC2"', new_components)) + " }'"]

    terraform_env_dir = settings.environments_path + "/terraform/environment"
    # terraform_releases_dir = settings.environments_path + "/terraform/releases"

    #    random_password = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(15))
    #    cidrs = extract_cidrs(env_name)

    tfstate_path = ["-state={}".format(state_path(env_name))]
    #    tf_subnet_cidrs = terraform_subnet_cidr_variables(cidrs)
    #    tf_userdata_path = ["-var userdata_path={}/general_environment/cloudinit.sh".format(settings.ndla_deploy_path)]
    #    tf_postgres_password = ["-var postgres_password={}".format(random_password)]
    tf_env_name = ["-var env_name={}".format(env_name)]
    tf_variables = ["-var timestamp=ts{}".format(datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))]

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
    os.chdir(terraform_env_dir)
    call(shlex.split("terraform get"))
    command_str = " ".join(
        ["terraform", command] + tfstate_path + tf_env_name + tf_variables + tfhealth_check_ovverides + [
            terraform_env_dir])
    print command_str
    call(shlex.split(command_str))

    # if command in ["plan", "apply"]:
    #     print(release_result.split("is called, Terraform can't guarantee this is what will execute.")[1])

    if command in ["apply"]:
        if new_components:
            make_initial_deploys(env_name, new_components)
        verify_elb_healthchecks(env_name)

    print_accountinfo(env_name)


def filter_component_list(components, env_name):
    applications = AWSClient().codedeploy.list_applications()[u'applications']
    filtered_components = []
    for component in components:
        component_name = component.replace("ndla/", "")
        application_name = env_name + '.' + component_name
        if application_name in applications:
            dep_groups = AWSClient().codedeploy.list_deployment_groups(
                applicationName=application_name)[u'deploymentGroups']
            if dep_groups:
                deployment_ids = \
                    AWSClient().codedeploy.list_deployments(applicationName=application_name,
                                                            deploymentGroupName=dep_groups[0],
                                                            includeOnlyStatuses=['Created', 'Queued', 'InProgress',
                                                                                 'Succeeded'])[u'deployments']
                if deployment_ids:
                    deployments = AWSClient().codedeploy.batch_get_deployments(deploymentIds=deployment_ids)
                    dep_statuses = list(set(map(lambda x: x[u'status'], deployments[u'deploymentsInfo'])))
                    warning_message(
                        "Deployment(s) with status(es) {} already found for {}. Not doing any initial deployments for it.".format(
                            dep_statuses, component))
                    continue
        filtered_components.append(component_name)
    return filtered_components


def verify_elb_healthchecks(env_name):
    cprint("\nVerifying all components in environment {} have ELB health checks".format(env_name), attrs=['bold'])
    auto_scaling_data = AWSClient().autoscaling.describe_auto_scaling_groups()[u'AutoScalingGroups']
    env_auto_scaling_data = filter(lambda x: env_tag(x[u'Tags'], env_name), auto_scaling_data)
    for auto_scaling_group in env_auto_scaling_data:
        if not auto_scaling_group[u'HealthCheckType'] == 'ELB':
            fail_with_message(
                "Autoscaling group with name {} doesn't have ELB health check (it has {}). Can't handle that.\nAborting...".format(
                    auto_scaling_group[u'AutoScalingGroupName'], auto_scaling_group[u'HealthCheckType']))
    milestone_message("All autoscaling groups in environment {} are set up with ELB health checks".format(env_name))


def env_tag(tags, env_name):
    for tag in tags:
        if tag[u'Key'] == 'Environment' and tag[u'Value'] == env_name:
            return True
    return False


def make_initial_deploys(env_name, components):
    cprint("\nMaking initial deployments for {}".format(components), attrs=['bold'])
    applications = AWSClient().codedeploy.list_applications()[u'applications']
    for component in components:
        component_name = component.replace("ndla/", "")
        application_name = env_name + '.' + component_name
        autoscaling_group_name = env_name + "-" + component_name
        if application_name in applications:
            milestone_message("Deploying component {} in environment {}".format(component, env_name))
            deploy(ComponentInfo(env_name, component, 'latest'))
            milestone_message(
                "Enabling ELB-healthcheck for component {} in environment {}".format(component, env_name))
            autoscaling_data = AWSClient().autoscaling.describe_auto_scaling_groups(
                AutoScalingGroupNames=[autoscaling_group_name])
            AWSClient().autoscaling.update_auto_scaling_group(AutoScalingGroupName=autoscaling_group_name,
                                                              HealthCheckType='ELB', HealthCheckGracePeriod=
                                                              autoscaling_data[u'AutoScalingGroups'][0][
                                                                  u'HealthCheckGracePeriod'])
        else:
            elbs = AWSClient().elb.describe_load_balancers()[u'LoadBalancerDescriptions']
            elb_names = map(lambda x: x[u'LoadBalancerName'], elbs)
            if application_name in elb_names:
                fail_with_message(
                    "Could not find described component {} in application list for environment {} {}."
                    "\nBut ELB named {} is found... Something is wrong."
                    "\nAborting...".format(component_name, env_name, applications, application_name))
            else:
                warning_message(
                    "Could not find described component {} in application list for environment {} {}. No ELB named {} found in list of ELB's either {}... Continuing...".format(
                        component_name, env_name, applications, application_name, elb_names))


def print_accountinfo(env_name):
    account_id = AWSClient().sts.get_caller_identity().get('Account')
    vpcs = AWSClient().ec2.describe_vpcs()
    print ("\nAccount used for env {}: {} containing the following vpc's:".format(colored(env_name, attrs=['bold']),
                                                                                  colored(account_id, 'yellow')))
    print ('\n'.join(
        '{} - (id:{})'.format(colored(get_name_tag(vpc.get(u'Tags')), 'cyan'), vpc.get(u'VpcId')) for vpc in
        vpcs.get(u'Vpcs')))


def get_output(variable, env_name):
    path = state_path(env_name)
    try:
        path = state_path(env_name)
        return subprocess.check_output(['terraform', 'output', "-state={}".format(path), variable]).rstrip()
    except subprocess.CalledProcessError:
        return colored(
            'ERROR - Could not read {} from environment {}. (statefile={})'.format(variable, env_name, path),
            'red')


def print_variables(env_name):
    make_sure_env_variables_are_set()

    print """
    # S3
    STORAGE_NAME={s3_bucketname}

    # PostgreSQL
    Databasenavn={postgres_name}
    Database-endpoint={postgres_endpoint}
    Database master user={postgres_user}
    Database master password={postgres_password}

    # IP-adresses
    Exposed (proxy) server={proxyserver_ip_public}, (internal:{proxyserver_ip_internal})
    DNS_SERVER=10.0.0.2
    API-server={apiserver_ip}

    """.format(s3_bucketname=get_output("s3_bucketname", env_name),
               proxyserver_ip_public=get_output("proxyserver_ip_public", env_name),
               proxyserver_ip_internal=get_output("proxyserver_ip_internal", env_name),
               apiserver_ip=get_output("apiserver_ip", env_name),
               postgres_name=get_output("postgres_name", env_name),
               postgres_endpoint=get_output("postgres_endpoint", env_name),
               postgres_user=get_output("postgres_user", env_name),
               postgres_password=get_output("postgres_password", env_name))


def validate_args(args, available_commands, available_envs):
    if args.command not in available_commands:
        fail_with_message("Invalid command: {}, gyldige er: {}".format(args.command, available_commands))
    if args.env not in available_envs:
        fail_with_message("Invalid env: {}, gyldige er: {}".format(args.env, available_envs))

    if args.new_components and len(args.new_components) != len(set(args.new_components)):
        fail_with_message("Invalid component list: {}. Each component must be unique.".format(args.new_components))

    if 'all' in args.new_components:
        if len(args.new_components) > 1:
            fail_with_message(
                "Invalid component list: {}. If using 'all' it must be the only item.".format(args.new_components))
    else:
        available_components = get_components_for_environment(args.env)
        for component in args.new_components:
            if component not in available_components:
                fail_with_message(
                    "Invalid component list: {}. Component {} is not applicable for environment {}.".format(
                        args.new_components, component, args.env))


def main(main_args):
    available_commands = ['plan', 'apply', 'refresh', 'destroy', 'print_variables']
    available_envs = remote_env_folders()
    components = get_components_for_environment('test')

    def parse_args(args):
        prog = "ndla aws"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script for verifying an environment on amazon",
            epilog="""Examples:
        $ {prog} plan <env> # Check inconsistensies between environment-description and running environment <env>.
        $ {prog} destroy <env> # Removes all services in the environment <env>. Needs an additional yes-answer.
        $ {prog} refresh <env> # Updates local cache of the running state in <env>.
        $ {prog} print_variables <env> # Prints defined variables regarding the environment <env>.
        $ {prog} apply <env> # Make environment <env> apply the description. Verify that all services are running, create non-existing services, and start non-running services.
        $ {prog} apply <env> <comp_a> <comp_b> # In addition to apply, make sure an initial deployment of <comp_a> and <comp_b> are done.
        $ {prog} apply <env> all # In addition to apply, make sure an initial deployment of all compontents are done.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(available_commands))
        parser.add_argument('env', help='environment')
        parser.add_argument('new_components', nargs='*',
                            help="List of one or more components which haven't been been deployed before in this "
                                 "environment and thus should have an initial deployment. Use 'all' if every component is new.")
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: available_commands, 2: available_envs}
        if len(main_args) > 2:
            available_values.update(dict.fromkeys(range(3, len(main_args)), components + ['all']))
        print ' '.join(autocomplete(main_args[1:], available_values))
    else:
        args = parse_args(main_args[1:])
        validate_args(args, available_commands, available_envs)

        if args.command == 'print_variables':
            print_variables(args.env)
        else:
            verify_environment(args.command, args.env, args.new_components)


if __name__ == '__main__':
    main(sys.argv[1:])
