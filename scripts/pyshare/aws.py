#!/usr/bin/env python3
# coding:utf-8

import argparse
import datetime
import os
import shlex
import sys
import json
import yaml
import re
import docker
import string
import tabulate
from subprocess import call, check_output
import subprocess
from shutil import make_archive, which
from termcolor import colored
from zipfile import ZipFile
from glob import glob

from . import ndla_settings as settings
from .Secrets import Secrets
from .gateway.ApiGateway import ApiGateway
from .gateway.Routing import Routing
from .gateway.Consumers import Consumers
from .componentinfo import ComponentInfo
from .database import Database
from .deploy import deploy
from .ndla_boto3 import AWSClient
from .ndla_utils import milestone_message, env_folders, autocomplete, fail_with_message, \
    warning_message, password_with_length, error_message, cd, get_all_aws_components, \
    get_selection, check_deploy_branch, info_message, generate_batch_zip, confirm, verify_env_variables_are_set, \
    environment_is_correctly_set_up
from .s3 import S3
from base64 import b64decode
from .ecr import ECR
from .ssh_utils import NDLASSHTunnel, get_running_ec2_instances, format_server_list, PortForward
from .Terraform import TerraformOutput, TerraformWorkspace
from . import grafana
from . import docker_version
from .kubectl import Secrets as K8SSecrets, ConfigMaps, Pods, Kubectl
from .helm import Helm
from io import BytesIO


def _remote_env_folders():
    return [x for x in env_folders() if x != "local"]


def _generate_lambda_function_zip_files(env_name):
    def old__generate_lambda_function_zip_files():
        with cd(settings.config_path + "/terraform/scripts"):
            with ZipFile("autoscaling_lambda_function.zip", "w") as zip:
                zip.write("autoscaling_lambda_function.py")
                zip.write("settings.py")

            with ZipFile("codedeploy_lambda_function.zip", "w") as zip:
                zip.write("codedeploy_lambda_function.py")
                zip.write("settings.py")

        with cd(settings.config_path + "/terraform/scripts"):
            publish_articles_path = "publish_articles"
            with cd(publish_articles_path):
                call("pip install -r requirements.txt -t .".split(" "))
            make_archive(publish_articles_path, "zip", publish_articles_path)

            index_searchapi_path = "index_searchapi"
            with cd(index_searchapi_path):
                call("pip install -r requirements.txt -t .".split(" "))
            make_archive(index_searchapi_path, "zip", index_searchapi_path)

            rds_cloudwatch_path = "cloudwatch_rds_alarm"
            with cd(rds_cloudwatch_path):
                call("pip install -r requirements.txt -t .".split(" "))
            make_archive(rds_cloudwatch_path, "zip", rds_cloudwatch_path)

        with cd(settings.config_path + "/terraform/scripts"):
            pdf_path = "pdf"
            with cd(pdf_path):
                call(shlex.split("npm install"))
                call(shlex.split("rm -rf node_modules/eslint*"))
                call(shlex.split("rm -rf node_modules/puppeteer/.local-chromium/*"))
            make_archive(pdf_path, "zip", pdf_path)

    def new__generate_lambda_function_zip_files():
        with cd(settings.config_path + "/terraform/scripts"):
            rds_cloudwatch_path = "cloudwatch_rds_alarm"
            with cd(rds_cloudwatch_path):
                call("pip install -r requirements.txt -t .".split(" "))
            make_archive(rds_cloudwatch_path, "zip", rds_cloudwatch_path)
            loggly_cloudwatch_path = "cloudwatch_logs_to_loggly"
            make_archive(loggly_cloudwatch_path, "zip", loggly_cloudwatch_path)

        with cd(settings.config_path + "/terraform/scripts"):
            pdf_path = "pdf"
            with cd(pdf_path):
                call(shlex.split("npm install"))
                call(shlex.split("rm -rf node_modules/eslint*"))
                call(shlex.split("rm -rf node_modules/puppeteer/.local-chromium/*"))
            make_archive(pdf_path, "zip", pdf_path)

    if settings.env_is_k8s_enabled(env_name):
        return new__generate_lambda_function_zip_files()
    else:
        return old__generate_lambda_function_zip_files()


def _generate_sitemap_zip_file():
    with cd(settings.batch_path):
        generate_batch_zip("sitemap.txt", "./sitemap.zip")
        with ZipFile("sitemap.zip", "a") as zipfile:
            zipfile.write("sitemap.sh")


def _get_name_tag(tags):
    tagdict = dict([(x['Key'], x['Value']) for x in tags or []])
    return tagdict.get('Name')


def _handle_domain(env_name, action, dns_name=None):
    def __old_handle_domain(env_name, action, dns_name=None):
        info_message("\nEditing main DNS", bold=True)
        if dns_name is None:
            dns_name = TerraformOutput(env_name).get('public_dns_name')

        change_batch = {
            'Changes': [{'Action': action, 'ResourceRecordSet': {'Name': dns_name, 'Type': 'NS', 'TTL': 60}}]}

        if action != 'DELETE':
            # Gets nameservers from current env before logging into prod
            nameservers = TerraformOutput(env_name).get('public_nameservers')
            resource_records = [{'Value': x} for x in nameservers]
            change_batch['Changes'][0]['ResourceRecordSet']['ResourceRecords'] = resource_records

        with AWSClient("prod") as client:  # Endringer i prod-DNS, må logge inn på den kontoen
            prod_zone_id = [zones for zones in client.route53.list_hosted_zones()['HostedZones'] if
                            zones['Config']['PrivateZone'] is False
                            and zones['Name'] == settings.route53_top_domain][0]['Id']
            if action == 'DELETE':
                record_sets = client.route53.list_resource_record_sets(HostedZoneId=prod_zone_id,
                                                                       StartRecordName=dns_name,
                                                                       StartRecordType='NS')
                nameservers = record_sets['ResourceRecordSets'][0]['ResourceRecords']
                change_batch['Changes'][0]['ResourceRecordSet']['ResourceRecords'] = nameservers

            client.route53.change_resource_record_sets(HostedZoneId=prod_zone_id, ChangeBatch=change_batch)
            milestone_message('Did {} the dns-name {} in prod-dns'.format(action, dns_name))

    def __new_handle_domain(env_name, action, dns_name=None):
        info_message("Editing prod DNS", bold=True)
        if dns_name is None:
            dns_name = TerraformOutput(env_name).get('route53_zone_name')

        change_batch = {
            'Changes': [{'Action': action, 'ResourceRecordSet': {'Name': dns_name, 'Type': 'NS', 'TTL': 60}}]}

        if action != 'DELETE':
            # Gets nameservers from current env before logging into prod
            nameservers = TerraformOutput(env_name).get('route53_name_servers')
            resource_records = [{'Value': x} for x in nameservers]
            change_batch['Changes'][0]['ResourceRecordSet']['ResourceRecords'] = resource_records

        with AWSClient("prod") as client:  # Endringer i prod-DNS, må logge inn på den kontoen
            prod_zone_id = [zones for zones in client.route53.list_hosted_zones()['HostedZones'] if
                            zones['Config']['PrivateZone'] is False
                            and zones['Name'] == settings.route53_top_domain][0]['Id']
            if action == 'DELETE':
                record_sets = client.route53.list_resource_record_sets(HostedZoneId=prod_zone_id,
                                                                       StartRecordName=dns_name,
                                                                       StartRecordType='NS')
                nameservers = record_sets['ResourceRecordSets'][0]['ResourceRecords']
                change_batch['Changes'][0]['ResourceRecordSet']['ResourceRecords'] = nameservers

            client.route53.change_resource_record_sets(HostedZoneId=prod_zone_id, ChangeBatch=change_batch)
            milestone_message('Did {} the dns-name {} in prod-dns'.format(action, dns_name))

    if settings.env_is_k8s_enabled(env_name):
        return __new_handle_domain(env_name, action, dns_name=None)
    else:
        return __old_handle_domain(env_name, action, dns_name=None)


def _get_terraform_dir(environment):
    return os.path.join(settings.terraform_env_dir(environment), environment)


def _initialize_local_state(env_name):
    def new__initialize_local_state(env_name):
        with cd(_get_terraform_dir(env_name), verbose=True):
            call(["terraform", "init"])

    def old__initialize_local_state(env_name):
        with cd(settings.terraform_env_dir(env_name)):
            call(["terraform", "init",
                  "-backend-config=bucket={}".format(settings.s3_bucket_terraform_state_files_name),
                  "-backend-config=key=terraform.tfstate",
                  "-backend-config=region=eu-central-1",
                  "-backend-config=encrypt=true",
                  ])

            if env_name not in TerraformWorkspace.workspaces(settings.terraform_env_dir):
                if not confirm("Workspace '{}' does not exist. Would you like to create it?".format(env_name),
                               default=False):
                    sys.exit(1)
                TerraformWorkspace.new_workspace(settings.terraform_env_dir, env_name)

    if settings.env_is_k8s_enabled(env_name):
        return new__initialize_local_state(env_name)
    else:
        return old__initialize_local_state(env_name)


def _call_terraform_on_env(command, env_name, new_components, skip_terraform=False):
    def new__call_terraform_on_env(command, env_name, new_components, skip_terraform):
        if not environment_is_correctly_set_up(env_name):
            error_message("Environment is not correctly set up. Bailing out")
            return

        if env_name == settings.production_environment and command in ["apply"]:
            if not confirm("Do you really want to alter {}?".format(env_name), default=False):
                milestone_message("Aborted altering of {}".format(env_name))
                return

        with AWSClient(env_name) as client:
            _initialize_local_state(env_name)

            if command != 'apply':
                new_components = []
            else:
                new_components = _massage_new_components_list(client, env_name, new_components)

            # TODO
            # old_dns_name = ''
            # if command == 'destroy':
            #     old_dns_name = TerraformOutput(env_name).get('public_dns_name')

            if command in ["plan", "apply"]:
                _generate_lambda_function_zip_files(env_name)

            if skip_terraform:
                warning_message("Skipping terraform execution...")
                return_code = 0
            else:
                with cd(_get_terraform_dir(env_name), verbose=True):
                    call(shlex.split("terraform get"))
                    return_code = call(shlex.split(f"terraform {command}"))

            if return_code != 0:
                fail_with_message("Terraform terminated with non-zero exit-code.")

            if command == "apply":
                _setup_servicemesh(env_name)
                db_secrets = _prepare_databases(env_name)
                _prepare_secrets(env_name, db_secrets, None)
                _prepare_configmaps(env_name)
                _make_initial_chart_deployments(env_name)
                _setup_api_gateway(env_name)
                # TODO: _handle_domain(env_name, 'UPSERT')
            # TODO
            #     grafana.add_data_source(env_name)
            # elif command == "destroy":
            #     _handle_domain(env_name, 'DELETE', old_dns_name)

            _print_accountinfo(client, env_name)
            milestone_message('Time: {}'.format(datetime.datetime.now().time().isoformat()))

    def old__call_terraform_on_env(command, env_name, new_components, skip_terraform):
        if env_name == settings.production_environment and command in ["apply"]:
            if not confirm("Do you really want to alter {}?".format(env_name), default=False):
                milestone_message("Aborted altering of {}".format(env_name))
                return

        os.environ["AWS_DEFAULT_REGION"] = "eu-central-1"

        with AWSClient(env_name) as client:
            verify_env_variables_are_set(env_name)
            _initialize_local_state(env_name)

            if command != 'apply':
                new_components = []
            else:
                new_components = _massage_new_components_list(client, env_name, new_components)

            old_dns_name = ''
            if command == 'destroy':
                old_dns_name = TerraformOutput(env_name).get('public_dns_name')

            _generate_sitemap_zip_file()

            if command in ["plan", "apply"]:
                _generate_lambda_function_zip_files(env_name)

            if skip_terraform:
                warning_message("Skipping terraform execution...")
                return_code = 0
            else:
                with TerraformWorkspace.in_workspace(settings.terraform_env_dir(env_name), env_name):
                    info_message("Current workspace: {}".format(TerraformWorkspace.current_workspace()))
                    call(shlex.split("terraform get"))

                    terraform_variables = _old_generate_terraform_variables(env_name, new_components)
                    command_str = " ".join(["terraform", command] + terraform_variables)
                    return_code = call(shlex.split(command_str))

            if return_code != 0:
                fail_with_message("Terraform terminated with non-zero exit-code.")

            if command == "apply":
                db_secrets = _prepare_databases(env_name)
                monitoring_secrets = _prepare_monitoring(env_name)
                _prepare_secrets(env_name, db_secrets, monitoring_secrets)
                if new_components:
                    _make_initial_deploys(client, env_name, new_components)
                _verify_elb_healthchecks(client, env_name)
                _setup_api_gateway(env_name)
                _handle_domain(env_name, 'UPSERT')
                grafana.add_data_source(env_name)
            elif command == "destroy":
                _handle_domain(env_name, 'DELETE', old_dns_name)

            _print_accountinfo(client, env_name)
            milestone_message('Time: {}'.format(datetime.datetime.now().time().isoformat()))

    if settings.env_is_k8s_enabled(env_name):
        return new__call_terraform_on_env(command, env_name, new_components, skip_terraform)
    else:
        return old__call_terraform_on_env(command, env_name, new_components, skip_terraform)


def _make_initial_chart_deployments(env):
    info_message("Checking for charts with missing deployment.", bold=True)

    skip_for_all = [settings.specific_env_deployments[e] for e in settings.specific_env_deployments]
    skip_for_all_flat = set([x for y in skip_for_all for x in y])
    skip_in_env = [x for x in skip_for_all_flat if x not in settings.specific_env_deployments.get(env, [])]

    deployed = Helm(env).list()
    deployed_charts = list(map(lambda c: "-".join(c.get("Chart").split("-")[:-1]), deployed))

    all_charts = map(lambda path: os.path.basename(path), glob(os.path.join(settings.charts_path, "*")))
    not_deployed = [x for x in all_charts if x not in deployed_charts and x not in skip_in_env]

    if not_deployed:
        warning_message("Found not deployed charts in environment '{}': '{}'".format(env, "', '".join(not_deployed)))
        if confirm("Do you want the latest version(s) to be attempted deployed by the script?", default=False):
            for chart in not_deployed:
                component = ComponentInfo(env, chart, "latest")
                deploy(component, skip_pact_verification=True)
        else:
            warning_message("The environment will be 'incomplete' until the components are deployed.\n"
                            "\tIf you to ignore a chart for deploy every time this script is ran, it should be added to the settings.")
    else:
        info_message("All charts has a deployment.")


def _old_generate_terraform_variables(env_name, new_components):
    random_password = password_with_length(15)

    tfhealth_check_ovverides = []
    if new_components:
        tfhealth_check_ovverides = [
            "-var health_check_override_map='{ " + ", ".join([x + ' = "EC2"' for x in new_components]) + " }'"]
    tf_env_name = ["-var env_name={}".format(env_name)]
    tf_variables = ["-var timestamp=ts{}".format(datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))]
    tf_postgres_password = ["-var postgres_password={}".format(random_password)]
    tfstate_refresh = ["-refresh=true"]
    return tf_env_name + tf_postgres_password + tf_variables + tfhealth_check_ovverides + tfstate_refresh


def _massage_new_components_list(aws_client, env_name, new_components):
    calculated_new_components = new_components

    if 'all' in calculated_new_components:
        calculated_new_components = get_all_aws_components()
    calculated_new_components = _filter_component_list(aws_client, calculated_new_components, env_name)

    return calculated_new_components


def _filter_component_list(aws_client, components, env_name):
    applications = aws_client.codedeploy.list_applications()['applications']
    filtered_components = []
    for component in components:
        component_name = component.replace("ndla/", "")
        application_name = env_name + '.' + component_name
        if application_name in applications:
            dep_groups = aws_client.codedeploy.list_deployment_groups(
                applicationName=application_name)['deploymentGroups']
            if dep_groups:
                deployment_ids = \
                    aws_client.codedeploy.list_deployments(applicationName=application_name,
                                                           deploymentGroupName=dep_groups[0],
                                                           includeOnlyStatuses=['Created', 'Queued', 'InProgress',
                                                                                'Succeeded'])['deployments']
                if deployment_ids:
                    deployments = aws_client.codedeploy.batch_get_deployments(deploymentIds=deployment_ids)
                    dep_statuses = list(set([x['status'] for x in deployments['deploymentsInfo']]))
                    warning_message(
                        "Deployment(s) with status(es) {} found for {}. Not doing any initial deployments for it.".format(
                            dep_statuses, component))
                    continue
        filtered_components.append(component_name)
    return filtered_components


def _verify_elb_healthchecks(aws_client, env_name):
    info_message("\nVerifying all components in environment {} have ELB health checks".format(env_name), bold=True)
    auto_scaling_data = aws_client.autoscaling.describe_auto_scaling_groups()['AutoScalingGroups']
    env_auto_scaling_data = [x for x in auto_scaling_data if _env_tag(x['Tags'], env_name)]
    for auto_scaling_group in env_auto_scaling_data:
        if not auto_scaling_group['HealthCheckType'] == 'ELB':
            fail_with_message(
                "Autoscaling group with name {} doesn't have ELB health check (it has {}). Can't handle that.\nAborting...".format(
                    auto_scaling_group['AutoScalingGroupName'], auto_scaling_group['HealthCheckType']))
    milestone_message("All autoscaling groups in environment {} are set up with ELB health checks".format(env_name))


def _env_tag(tags, env_name):
    for tag in tags:
        if tag['Key'] == 'Environment' and tag['Value'] == env_name:
            return True
    return False


def _make_initial_deploys(aws_client, env_name, components):
    info_message("\nMaking initial deployments for {}".format(components), bold=True)
    applications = aws_client.codedeploy.list_applications()['applications']
    for component in components:
        component_name = component.replace("ndla/", "")
        application_name = env_name + '.' + component_name
        autoscaling_group_name = env_name + "-" + component_name
        if application_name in applications:
            milestone_message("Deploying component {} in environment {}".format(component, env_name))
            deploy(ComponentInfo(env_name, component, 'latest'))
            milestone_message(
                "Enabling ELB-healthcheck for component {} in environment {}".format(component, env_name))
            autoscaling_data = aws_client.autoscaling.describe_auto_scaling_groups(
                AutoScalingGroupNames=[autoscaling_group_name])
            aws_client.autoscaling.update_auto_scaling_group(AutoScalingGroupName=autoscaling_group_name,
                                                             HealthCheckType='ELB',
                                                             HealthCheckGracePeriod=
                                                             autoscaling_data['AutoScalingGroups'][0][
                                                                 'HealthCheckGracePeriod'])
        else:
            elbs = aws_client.elb.describe_load_balancers()['LoadBalancerDescriptions']
            elb_names = [x['LoadBalancerName'] for x in elbs]
            if application_name in elb_names:
                fail_with_message(
                    "Could not find described component {} in application list for environment {} {}."
                    "\nBut ELB named {} is found... Something is wrong."
                    "\nAborting...".format(component_name, env_name, applications, application_name))
            else:
                warning_message(
                    "Could not find described component {} in application list for environment {} {}. No ELB named {} found in list of ELB's either {}... Continuing...".format(
                        component_name, env_name, applications, application_name, elb_names))


def _print_accountinfo(aws_client, env_name):
    account_id = aws_client.sts.get_caller_identity().get('Account')
    vpcs = aws_client.ec2.describe_vpcs()
    print("\nAccount used for env {}: {} containing the following vpc's:".format(colored(env_name, attrs=['bold']),
                                                                                 colored(account_id, 'yellow')))
    print('\n'.join(
        '{} - (id:{})'.format(colored(_get_name_tag(vpc.get('Tags')), 'cyan'), vpc.get('VpcId')) for vpc in
        vpcs.get('Vpcs')))


def _prepare_monitoring(env_name):
    if env_name != "test":
        return {}

    grafana_access_keys = TerraformOutput(env_name).grafana()
    if not grafana_access_keys:
        return {}

    return {
        "monitoring": {
            "AWS_ACCESS_KEY_ID": grafana_access_keys["grafana_access_key_id"],
            "AWS_SECRET_ACCESS_KEY": grafana_access_keys["grafana_access_key_secret"],
        }
    }


def _prepare_secrets(env_name, db_secrets, monitoring_secrets):
    def new__prepare_secrets(env_name, db_secrets):
        info_message("Preparing component secrets", bold=True)
        for secret in db_secrets:
            secret_name = "{}-database".format(secret["component_name"])
            K8SSecrets(env_name).apply(secret_name, secret["secrets"])

        component_secrets = _get_component_secrets(env_name)
        for component_name in component_secrets.keys():
            secret_name = f"{component_name}-secrets"
            secrets, namespace = component_secrets[component_name]
            K8SSecrets(env_name).apply(secret_name, secrets, namespace)

    def old__prepare_secrets(env_name, db_secrets, monitoring_secrets):
        component_secrets = _get_component_secrets(env_name)
        component_names = set(
            list(db_secrets.keys()) + list(component_secrets.keys()) + list(monitoring_secrets.keys()))

        bucket = "%s.secrets.ndla" % env_name
        for component_name in component_names:
            secrets = dict(list(db_secrets.get(component_name, {}).items()) +
                           list(component_secrets.get(component_name, ({}, None))[0].items()) +
                           list(monitoring_secrets.get(component_name, {}).items()))
            file_name = "{}.secrets".format(component_name)

            milestone_message("Uploading to S3: bucket = {}, file name = {}".format(bucket, file_name))
            S3(bucket, env_name).upload_as_json(file_name, secrets)

    if settings.env_is_k8s_enabled(env_name):
        return new__prepare_secrets(env_name, db_secrets)
    else:
        return old__prepare_secrets(env_name, db_secrets, monitoring_secrets)


def _get_elasticsearch_configs(env_name):
    return TerraformOutput(env_name).elasticsearch_endpoints()


def _setup_servicemesh(env_name):
    info_message("Applying linkerd service mesh", bold=True)
    linkerd_yaml_str = __get_linkerd_install_config(env_name)
    if linkerd_yaml_str:
        ctl = Kubectl(env_name)
        ctl.apply_raw(linkerd_yaml_str)
        ctl.execute_raw("annotate --overwrite namespace default linkerd.io/inject=enabled")


def __get_linkerd_install_config(env):
    if which("linkerd"):
        check_code = call(["linkerd", "--context", env, "check"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if check_code == 0:
            info_message("Linkerd seems successfully installed.")
        else:
            warning_message("Linkerd installation not found.")
            if confirm("Do you want this script to attempt installation?", default=False):
                try:
                    output = check_output(["linkerd", "--context", env, "install", "--proxy-auto-inject"])
                    return str(output, 'utf-8')
                except subprocess.CalledProcessError as e:
                    try:
                        info_message("Linkerd seems to already be installed, attempting upgrade.")
                        output = check_output(["linkerd", "--context", env, "upgrade", "--proxy-auto-inject"])
                        return str(output, 'utf-8')
                    except subprocess.CalledProcessError as e:
                        warning_message(
                            "Something went wrong when installing/upgrading linkerd, check config or run in docker...")
    else:
        warning_message("Could not check linkerd installation, because 'linkerd' cli was missing from path.")
    return None


def _prepare_configmaps(env_name):
    def prepare_elasticsearch_configmaps():
        configs = _get_elasticsearch_configs(env_name)
        endpoints = configs["endpoints"]
        region = configs["region"]
        for component_name in endpoints.keys():
            config_name = "{}-search".format(component_name)
            config = {
                "SEARCH_REGION": region,
                "SEARCH_SERVER": "http://{}".format(endpoints[component_name]),
            }
            ConfigMaps(env_name).apply(config_name, config)

    def prepare_common_configmap():
        tf_out = TerraformOutput(env_name)
        attachment_bucket = tf_out.get("article-api-attachments-s3-bucket-name")
        audio_bucket = tf_out.get("audio-api-s3-bucket-name")
        image_bucket = tf_out.get("image-api-s3-bucket-name")

        config = {
            "NDLA_ENVIRONMENT": env_name,
            "NDLA_IS_KUBERNETES": "henrik",
            "AUDIO_API_HOST": "audio-api",
            "IMAGE_API_HOST": "image-api",
            "ARTICLE_API_HOST": "article-api",
            "DRAFT_API_HOST": "draft-api",
            "SEARCH_API_HOST": "search-api",
            "LEARNINGPATH_API_HOST": "learningpath-api",
            "LISTING_API_HOST": "listing-api",
            "CONCEPT_API_HOST": "concept-api",
            "API_GATEWAY_HOST": "api-gateway",
            "ARTICLE_IMPORT_HOST": "article-import",
            "ARTICLE_ATTACHMENT_S3_BUCKET": attachment_bucket,
            "AUDIO_FILE_S3_BUCKET": audio_bucket,
            "IMAGE_FILE_S3_BUCKET": image_bucket
        }
        ConfigMaps(env_name).apply(settings.common_configmap_name, config)

    prepare_elasticsearch_configmaps()
    prepare_common_configmap()


def _prepare_databases(env_name):
    def new__prepare_databases(env_name):
        db_properties = []
        info_message("Preparing databases", bold=True)
        databases = TerraformOutput(env_name).databases()

        for db_name, db_details in list(databases.items()):
            user_password = password_with_length(15)
            component_name = db_name

            info_message(f"Preparing database for '{component_name}'")

            db_host = re.sub(":\d+$", "", db_details["host"])  # strip port from hostname

            with PortForward(env_name, db_host, db_details["port"], 9000) as tunnel:
                database = Database(tunnel.local_bind_address, tunnel.local_bind_port, db_details["database"],
                                    db_details["user"],
                                    db_details["password"])
                user_created = database.create_schema_and_user_if_not_existing(db_details["schema"], user_password)

            if user_created:
                milestone_message("Database initialized for {}".format(db_name))

                db_properties.append({
                    "component_name": component_name,
                    "secrets": {
                        "META_USER_NAME": db_details["schema"],
                        "META_PASSWORD": user_password,
                        "META_RESOURCE": db_details["database"],
                        "META_SERVER": db_host,
                        "META_PORT": db_details["port"],
                        "META_SCHEMA": db_details["schema"],
                    }
                })

        return db_properties

    def old__prepare_databases(env_name):
        db_properties = {}
        info_message("\nPreparing databases", bold=True)
        databases = TerraformOutput(env_name).databases()

        for db_name, db_details in list(databases.items()):
            user_password = password_with_length(15)
            component_name = db_name.replace("-postgres", "")

            with NDLASSHTunnel(env_name, component_name, db_details["host"], int(db_details["port"])) as tunnel:
                database = Database(tunnel.local_bind_address, tunnel.local_bind_port, db_details["database"],
                                    db_details["user"], db_details["password"])
                user_created = database.create_schema_and_user_if_not_existing(db_details["schema"], user_password)

            if user_created:
                milestone_message("Database initialized for {} and info posted to secrets file in s3.".format(db_name))
                db_properties[component_name] = {
                    "META_USER_NAME": db_details["schema"],
                    "META_PASSWORD": user_password,
                    "META_RESOURCE": db_details["database"],
                    "META_SERVER": db_details["host"],
                    "META_PORT": db_details["port"],
                    "META_SCHEMA": db_details["schema"],
                }

        return db_properties

    if settings.env_is_k8s_enabled(env_name):
        return new__prepare_databases(env_name)
    else:
        return old__prepare_databases(env_name)


def _get_component_secrets(env_name):
    component_secrets_properties = {}

    for component_name, component_secrets in Secrets().get_secrets():
        env_key = env_name if env_name in component_secrets else "test"
        namespace = component_secrets.get("namespace")
        component_secrets_properties[component_name] = (component_secrets[env_key], namespace)

    return component_secrets_properties


def _setup_api_gateway(env_name):
    def _new__setup_api_gateway(env_name):
        try:
            with Pods.PortForward(env_name, "api-gateway", 8001) as tunnel:
                api_gateway = ApiGateway(env_name, tunnel)

                consumers = Consumers(env_name, api_gateway)
                consumers.setup_consumers()
                consumers.setup_anonymous_access()

                Routing(env_name, api_gateway).setup_routing()
        except:
            error_message(
                "Could not set up api-gateway correctly. This means the env will not work properly. Aborting...")
            raise

    def _old__setup_api_gateway(env_name):
        info_message("\nPreparing api-gateway", bold=True)
        endpoints = TerraformOutput(env_name).endpoints()
        try:
            with NDLASSHTunnel(env_name, "api-gateway", "localhost", 8001) as tunnel:
                api_gateway = ApiGateway(env_name, tunnel)
                Consumers(env_name, api_gateway).setup_consumers()
                Consumers(env_name, api_gateway).setup_anonymous_access()
                Routing(env_name, api_gateway, endpoints=endpoints).setup_routing()
        except:
            error_message(
                'Could not set up api-gateway correctly. This means the env will not work properly. Aborting...')
            raise

    if settings.env_is_k8s_enabled(env_name):
        return _new__setup_api_gateway(env_name)
    else:
        return _old__setup_api_gateway(env_name)


def _validate_args(args, available_commands):
    if args.command not in available_commands:
        fail_with_message("Invalid command: {}, valid commands are: {}".format(args.command, available_commands))

    if args.components and len(args.components) != len(set(args.components)):
        fail_with_message("Invalid component list: {}. Each component must be unique.".format(args.components))

    if 'all' in args.components:
        if len(args.components) > 1:
            fail_with_message(
                "Invalid component list: {}. If using 'all' it must be the only item.".format(args.components))
    else:
        available_components = get_all_aws_components()
        for component in args.components:
            if component not in available_components:
                fail_with_message(
                    "Invalid component list: {}. Component {} is not applicable for environment {}.".format(
                        args.components, component, args.env))


def _kill_server(env):
    instances = get_running_ec2_instances(env)
    meta = []
    for server in instances:
        instance = server["instance"]
        meta.append({
            "name": server["name"],
            "ami id": instance.image_id,
            "created": instance.launch_time,
            "instance": instance
        })

    meta = sorted(meta, key=lambda x: x["name"])

    print(format_server_list(meta))
    selection = get_selection("Select server to kill", 0, len(meta))

    instance_to_kill = meta[selection]
    warning_message("Are you sure you would like to kill {}? (yes/no): ".format(list(instance_to_kill.values())))
    choice = input().strip()

    if choice != "yes":
        milestone_message("Ok, I will not kill it")
        return
    milestone_message("Killing server")
    kill_status = instance_to_kill["instance"].terminate()
    print(json.dumps(kill_status, indent=4))


def _assume_role(env):
    with AWSClient(env) as client:
        creds = client.aws_creds
        for key in creds:
            print("export {}={}".format(key.upper(), creds[key]))


def _get_container_versions(env, with_commit_message, release_date, components):
    def old_versions():
        return docker_version.get_container_versions(env, with_commit_message, release_date, components)

    def new_versions():
        releases = Helm(env).list()
        headers = [
            "#",
            "COMPONENT_NAME",
            "RELEASE_NAME",
            "REVISION",
            "STATUS",
            "IMAGE_VERSION",
            "CHART_VERSION",
            "UPDATED"
        ]

        formatted_release_rows = []
        for idx, release in enumerate(releases):
            component_name = "-".join(release['Chart'].split('-')[:-1])
            image_version = release['AppVersion']

            formatted_release_rows.append([
                idx,
                component_name,
                release['Name'],
                release['Revision'],
                release['Status'],
                image_version,
                release['Chart'].split('-')[-1],
                release['Updated']
            ])

        formatted_string = tabulate.tabulate(formatted_release_rows, headers, tablefmt="plain")
        print(formatted_string)

    if settings.env_is_k8s_enabled(env):
        return new_versions()
    else:
        return old_versions()


def main(main_args):
    available_commands = ['plan', 'apply', 'refresh', 'destroy', 'killserver', 'versions', 'assumerole']
    available_envs = _remote_env_folders()
    components = get_all_aws_components()

    def parse_args(args):
        prog = "ndla aws"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script for verifying an environment on amazon",
            epilog="""Examples:
        $ {prog} plan <env> # Check inconsistensies between environment-description and running environment <env>.
        $ {prog} destroy <env> # Removes all services in the environment <env>. Needs an additional yes-answer.
        $ {prog} refresh <env> # Updates local cache of the running state in <env>.
        $ {prog} apply <env> # Make environment <env> apply the description. Verify that all services are running, create non-existing services, and start non-running services.
        $ {prog} apply <env> <comp_a> <comp_b> # In addition to apply, make sure an initial deployment of <comp_a> and <comp_b> are done.
        $ {prog} apply <env> -n # Don't do any deploys of new components.
        $ {prog} versions <env> # List the container versions for all servers.
        $ {prog} versions <env> -w # Add the latest commit message and date to the list.
        $ {prog} versions <env> -r # Show the date of the current release for each server.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(available_commands))
        parser.add_argument('env', help='environment')
        parser.add_argument('components', default=['all'], nargs='*',
                            help="List of one or more components which haven't been been deployed before in this "
                                 "environment and thus should have an initial deployment. Default is deploy of all components. Use --no-deploy to omit deployment.")
        parser.add_argument("-n", "--no-deploy", help="Don't deploy new components in environment",
                            action="store_true"),
        parser.add_argument("-w", "--with-commit-message",
                            help="Only used for {prog} versions <env>.".format(prog=prog), action="store_true"),
        parser.add_argument("--skip-terraform", "-s",
                            help="Skip terraform execution for {prog} apply <env>.\n"
                                 "Useful for debugging commands ran after terraform apply.".format(prog=prog),
                            action="store_true")
        parser.add_argument("-r", "--release-date",
                            help="Only used for {prog} versions <env>. This takes precedence over '-w'.".format(
                                prog=prog), action="store_false")
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: available_commands, 2: available_envs}
        if len(main_args) > 2:
            available_values.update(dict.fromkeys(list(range(3, len(main_args))), components + ['all']))
        print(' '.join(autocomplete(main_args[1:], available_values)))
        return

    else:
        check_deploy_branch()

    args = parse_args(main_args[1:])
    _validate_args(args, available_commands)

    if args.no_deploy:
        args.components = []

    if args.command == "killserver":
        _kill_server(args.env)

    elif args.command == "assumerole":
        _assume_role(args.env)

    elif args.command == "versions":
        _get_container_versions(args.env, args.with_commit_message, args.release_date, args.components)

    else:
        _call_terraform_on_env(args.command, args.env, args.components, args.skip_terraform)


if __name__ == '__main__':
    main(sys.argv[1:])
