#!/usr/bin/env python3
# coding:utf-8

from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime
import json
import multiprocessing.dummy
import os
import re
import shlex
import subprocess
from argparse import RawTextHelpFormatter
from glob import glob
from shutil import make_archive, which
from subprocess import call
from typing import Dict, List, Tuple, Any, Union
from argparse import Namespace, ArgumentParser

import tabulate
from ruamel import yaml
from termcolor import colored

from . import ndla_settings as settings
from . import terraform_utils
from .Secrets import Secrets
from .Terraform import TerraformOutput
from .command import Command
from .componentinfo import ComponentInfo
from .database import Database
from .deploy import deploy
from .gateway.ApiGateway import ApiGateway
from .gateway.Consumers import Consumers
from .gateway.Routing import Routing
from .helm import Helm
from .kubectl import Pods, Kubectl
from .ndla_boto3 import AWSClient
from .ndla_utils import (
    milestone_message,
    env_folders,
    fail_with_message,
    warning_message,
    error_message,
    cd,
    get_all_chart_components,
    get_selection,
    info_message,
    confirm,
    environment_is_correctly_set_up,
)
from .ssh_utils import get_running_ec2_instances, format_server_list, PortForward


def _remote_env_folders() -> list[str]:
    return [x for x in env_folders() if x != "local"]


def _generate_lambda_function_zip_files(env_name: str) -> None:
    with cd(settings.config_path + "/terraform/scripts"):
        rds_cloudwatch_path = "cloudwatch_rds_alarm"
        with cd(rds_cloudwatch_path):
            call("pip3 install -r requirements.txt -t .".split(" "))
        make_archive(rds_cloudwatch_path, "zip", rds_cloudwatch_path)


def _get_name_tag(tags: list[dict[str, str]]) -> str | None:
    tagdict = dict([(x["Key"], x["Value"]) for x in tags or []])
    return tagdict.get("Name")


def _initialize_local_state(env_name: str) -> None:
    for path in terraform_utils.terraform_env_dirs(env_name):
        terraform_utils.initialize_terraform(path)


def _call_terraform_on_env(
    command: str,
    env_name: str,
    skip_terraform: bool = False,
    only_terraform: bool = False,
    tfenvs: list[str] | None = None,
) -> None:
    if tfenvs is None:
        tfenvs = []

    if not environment_is_correctly_set_up():
        error_message("Environment is not correctly set up. Bailing out")
        return

    if env_name == settings.production_environment and command in ["apply"]:
        if not confirm(
            "Do you really want to alter {}?".format(env_name), default=False
        ):
            milestone_message("Aborted altering of {}".format(env_name))
            return

    with AWSClient(env_name) as client:
        _initialize_local_state(env_name)

        if command in ["plan", "apply"]:
            _generate_lambda_function_zip_files(env_name)

        if skip_terraform:
            warning_message("Skipping terraform execution...")
        else:
            _call_terraform_for_all_states(command, env_name, tfenvs)

        if command == "apply" and not only_terraform:
            _setup_servicemesh(env_name)
            _prepare_databases(env_name)
            _make_initial_chart_deployments(env_name)
        _print_accountinfo(client, env_name)
        milestone_message("Time: {}".format(datetime.datetime.now().time().isoformat()))


def _call_terraform_for_all_states(
    command: str, env_name: str, tfenvs: list[str]
) -> None:
    for path in terraform_utils.terraform_env_dirs(env_name):
        with cd(path, verbose=True):
            call(shlex.split("terraform get"))

            variable_command = "".join([f" -var {var}" for var in tfenvs or []])
            built_command = f"terraform {command}{variable_command}"

            return_code = call(shlex.split(built_command))
            if return_code != 0:
                fail_with_message("Terraform terminated with non-zero exit-code.")


def _make_initial_chart_deployments(env: str) -> None:
    info_message("Checking for charts with missing deployment.", bold=True)

    skip_for_all = [
        settings.specific_env_deployments[e] for e in settings.specific_env_deployments
    ]
    skip_for_all_flat = set([x for y in skip_for_all for x in y])
    blacklisted_in_env = settings.blacklisted_deployments.get(env, [])
    skip_in_env = set(
        [
            x
            for x in skip_for_all_flat
            if x not in settings.specific_env_deployments.get(env, [])
        ]
        + blacklisted_in_env
    )

    helm_cli = Helm(env)
    deployed = helm_cli.list()
    deployed_charts = ["-".join(c["chart"].split("-")[:-1]) for c in deployed]
    all_charts = map(
        lambda path: str(os.path.basename(path)),
        glob(os.path.join(settings.charts_path, "*")),
    )
    not_deployed = [
        x for x in all_charts if x not in deployed_charts and x not in skip_in_env
    ]

    deployed_blacklisted = [
        chart
        for chart in deployed
        if "-".join(chart["chart"].split("-")[:-1]) in blacklisted_in_env
    ]
    if deployed_blacklisted:
        warning_message(
            "Found blacklisted deployments in environment '{}': '{}'".format(
                env, "', '".join(str(deployed_blacklisted))
            )
        )
        if confirm(
            "Do you want this script to attempt purging the releases?", default=False
        ):
            for chart in deployed_blacklisted:
                if not helm_cli.purge_release_name(chart["name"]):
                    error_message(f"Purging {chart.get('chart')} failed...")

    if not_deployed:
        warning_message(
            "Found not deployed charts in environment '{}': '{}'".format(
                env, "', '".join(not_deployed)
            )
        )
        if confirm(
            "Do you want the latest version(s) to be attempted deployed by the script?",
            default=False,
        ):
            for chart_name in not_deployed:
                component = ComponentInfo(env, chart_name, "latest")
                deploy(component)
        else:
            warning_message(
                "The environment will be 'incomplete' until the components are deployed.\n"
                "\tIf you to ignore a chart for deploy every time this script is ran, it should be added to the settings."
            )
    else:
        milestone_message("All charts has a deployment.")


def _print_accountinfo(aws_client: AWSClient, env_name: str) -> None:
    account_id = aws_client.sts.get_caller_identity().get("Account")
    vpcs = aws_client.ec2.describe_vpcs()
    print(
        "\nAccount used for env {}: {} containing the following vpc's:".format(
            colored(env_name, attrs=["bold"]), colored(account_id, "yellow")
        )
    )
    print(
        "\n".join(
            "{} - (id:{})".format(
                colored(_get_name_tag(vpc.get("Tags")) or "", "cyan"), vpc.get("VpcId")
            )
            for vpc in vpcs.get("Vpcs")
        )
    )


def _setup_servicemesh(env_name: str) -> None:
    ok = __check_linkerd_installation(env_name)
    if ok:
        info_message(
            "Annotating default namespace for linkerd service mesh sidecar injection",
            bold=True,
        )
        ctl = Kubectl(env_name)
        ctl.execute_raw(
            "annotate --overwrite namespace default linkerd.io/inject=enabled"
        )


def __check_linkerd_installation(env: str) -> bool:
    if which("linkerd"):
        check_code = call(
            ["linkerd", "--context", env, "check"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if check_code == 0:
            info_message("Linkerd check was successful.")
            return True
        else:
            warning_message("Linkerd check was not successful.")
    else:
        warning_message(
            "Could not check linkerd installation, because 'linkerd' cli was missing from path."
        )
    return False


def _prepare_database(
    env_name__db_name__db_details: Tuple[str, str, dict[str, Any]],
) -> None:
    env_name, db_name, db_details = env_name__db_name__db_details

    user_password = db_details["user_password"]
    component_name = db_name

    info_message(f"Preparing database for '{component_name}'")

    db_host = re.sub(":\\d+$", "", db_details["host"])  # strip port from hostname

    with PortForward(env_name, db_host, db_details["port"]) as tunnel:
        database = Database(
            tunnel.local_bind_address,
            tunnel.local_bind_port,
            db_details["database"],
            db_details["user"],
            db_details["password"],
        )
        database.create_schema_and_user_if_not_existing(
            db_details["schema"], user_password
        )

        milestone_message("Database initialized or updated for {}".format(db_name))


def _prepare_databases(env_name: str) -> list[tuple[Any, ...]]:
    info_message("Preparing databases", bold=True)
    databases = TerraformOutput(env_name).databases()

    dbs_with_env = list(map(lambda x: (env_name,) + x, databases.items()))
    with multiprocessing.dummy.Pool(len(databases)) as p:
        db_properties = p.map(_prepare_database, dbs_with_env)

    return list(filter(lambda x: x is not None, db_properties))


def _get_component_secrets(env_name: str) -> dict[str, Tuple[str, str]]:
    component_secrets_properties = {}

    for component_name, component_secrets in Secrets().get_secrets():
        env_key = env_name if env_name in component_secrets else "test"
        namespace = component_secrets.get("namespace")
        component_secrets_properties[component_name] = (
            component_secrets[env_key],
            namespace,
        )

    return component_secrets_properties


def _setup_api_gateway(env_name: str) -> None:
    if not confirm(
        "Do you want to proceed with api-gateway configuration (This will result in a short hiccup)..."
    ):
        return

    try:
        with Pods.PortForward(env_name, "api-gateway", 8001) as tunnel:
            api_gateway = ApiGateway(env_name, tunnel)

            consumers = Consumers(env_name, api_gateway)
            consumers.setup_consumers()
            consumers.setup_anonymous_access()

            Routing(env_name, api_gateway).setup_routing()
    except:
        error_message(
            "Could not set up api-gateway correctly. This means the env will not work properly. Aborting..."
        )
        raise


def _validate_args(args: Namespace, available_commands: list[str]) -> None:
    if args.subcommand not in available_commands:
        fail_with_message(
            "Invalid command: {}, valid commands are: {}".format(
                args.subcommand, available_commands
            )
        )

    if args.components and len(args.components) != len(set(args.components)):
        fail_with_message(
            "Invalid component list: {}. Each component must be unique.".format(
                args.components
            )
        )

    if "all" in args.components:
        if len(args.components) > 1:
            fail_with_message(
                "Invalid component list: {}. If using 'all' it must be the only item.".format(
                    args.components
                )
            )
    else:
        available_components = get_all_chart_components()
        for component in args.components:
            if component not in available_components:
                fail_with_message(
                    "Invalid component list: {}. Component {} is not applicable for environment {}.".format(
                        args.components, component, args.env
                    )
                )


def _kill_server(env: str) -> None:
    instances = get_running_ec2_instances(env)
    meta = []
    for server in instances:
        instance = server["instance"]
        meta.append(
            {
                "name": server["name"],
                "ami id": instance.image_id,
                "created": instance.launch_time,
                "instance": instance,
            }
        )

    meta = sorted(meta, key=lambda x: x["name"])

    print(format_server_list(meta))
    selection = get_selection("Select server to kill", 0, len(meta))

    instance_to_kill = meta[selection]
    warning_message(
        "Are you sure you would like to kill {}? (yes/no): ".format(
            list(instance_to_kill.values())
        )
    )
    choice = input().strip()

    if choice != "yes":
        milestone_message("Ok, I will not kill it")
        return
    milestone_message("Killing server")
    kill_status = instance_to_kill["instance"].terminate()
    print(json.dumps(kill_status, indent=4))


def _assume_role(env: str) -> None:
    with AWSClient(env) as client:
        creds = client.aws_credentials or {}
        for key in creds:
            print("export {}={}".format(key.upper(), creds[key]))


def __print_legend() -> None:
    legend_rows = [
        colored("Green: Latest version", "green"),
        colored("Yellow: Not latest version", "yellow"),
    ]
    print("Legend:")
    for row in legend_rows:
        print(f"\t{row}")
    print("")


chart_version_exclusions = ["cluster-autoscaler", "ndla-ingress"]


def _get_container_versions(env: str) -> None:
    helm = Helm(env)
    releases = helm.list()
    latest_releases = helm.get_all_latest()

    headers = [
        "#",
        "COMPONENT_NAME",
        "RELEASE_NAME",
        "REVISION",
        "STATUS",
        "IMAGE_VERSION",
        "CHART_VERSION",
        "UPDATED",
    ]

    formatted_release_rows = []

    __print_legend()

    for idx, release in enumerate(releases):
        component_name = "-".join(release["chart"].split("-")[:-1])
        image_version = release["app_version"]
        chart_version = release["chart"].split("-")[-1]
        latest = latest_releases.get(component_name)
        latest_version: str | None = None
        latest_chart_version: str | None = None

        if latest:
            latest_version = latest.get("app_version")
            if component_name not in chart_version_exclusions:
                latest_chart_version = latest.get("chart_version")

        if latest_version and latest_version == image_version:
            image_version = colored(image_version, "green")
        elif latest_version and latest_version != image_version:
            image_version = colored(image_version, "yellow")

        if latest_chart_version and latest_chart_version == chart_version:
            chart_version = colored(chart_version, "green")
        elif latest_chart_version and latest_chart_version != image_version:
            chart_version = colored(chart_version, "yellow")

        formatted_release_rows.append(
            [
                idx,
                component_name,
                release["name"],
                release["revision"],
                release["status"],
                image_version,
                chart_version,
                release["updated"],
            ]
        )

    formatted_string = tabulate.tabulate(
        formatted_release_rows, headers, tablefmt="plain"
    )
    print(formatted_string)


def _get_chart_values(helm: Helm, component: str) -> str:
    values = helm.get_values(component)
    return values


def _process_template(content: str) -> dict[str, Any]:
    documents = content.strip().split("---")
    results = {}

    for document in documents:
        if document.strip():
            lines = document.strip().split("\n")
            current_key = None
            current_yaml = []

            for line in lines:
                if line.startswith("# Source:"):
                    if current_key and current_yaml:
                        yaml_content = "\n".join(current_yaml)
                        yaml_data = yaml.safe_load(yaml_content)
                        results[current_key] = yaml_data
                        current_yaml = []
                    current_key = line.split("/")[-1].split(".")[0]
                else:
                    current_yaml.append(line)

            if current_key and current_yaml:
                yaml_content = "\n".join(current_yaml)
                yaml_data = yaml.safe_load(yaml_content)
                results[current_key] = yaml_data
    return results


def _get_template_values(helm: Helm, component: str) -> dict[str, Any]:
    chart_value = _get_chart_values(helm, component)
    templates = _process_template(chart_value)
    return templates


def _get_local_template_values(
    env: str,
    helm: Helm,
    component: str,
    release: str,
    override_values: str | None = None,
) -> dict[str, Any]:
    values = helm.create_temp_template(env, component)
    templates = _process_template(values)
    templates = replace_all(templates, "release-name", f"{release}")
    return templates


def find_in_dict(data: dict, key: str):
    if key in data:
        return data[key]
    for value in data.values():
        if isinstance(value, dict):
            result = find_in_dict(value, key)
            if result is not None:
                return result
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    result = find_in_dict(item, key)
                    if result is not None:
                        return result
    return None


def update_local_charts(path: str, template_values: dict[str, Any]) -> None:
    placeholder_pattern = re.compile(r"(\w+):\s+PLACEHOLDER")
    for root, _, files in os.walk(path):
        for file in files:
            if file.endswith(".yaml"):
                file_path = os.path.join(root, file)
                with open(file_path, "r") as f:
                    content = f.read()
                    matches = placeholder_pattern.findall(content)
                    for match in matches:
                        key = match
                        value = find_in_dict(template_values, key)
                        version = find_in_dict(template_values, "chartversion")
                        image = find_in_dict(template_values, "image")
                        if version is not None:
                            content = content.replace(
                                "version: PLACEHOLDER", f"version: {version}"
                            )
                        if value is not None:
                            content = content.replace(
                                "appVersion: PLACEHOLDER", f"appVersion: {value}"
                            )
                        if image is not None:
                            tag = image.split(":")[-1]
                            content = content.replace("tag: PLACEHOLDER", f"tag: {tag}")
                        else:
                            print(f"Key: {key} not found in template_values")
                with open(file_path, "w") as f:
                    f.write(content)


def reset_charts(path: str, original_content: dict[str, str]) -> None:
    for file_path, content in original_content.items():
        with open(file_path, "w") as f:
            f.write(content)


def check_chart_status(helm: Helm, env: str, component: str) -> bool:
    template_values = _get_template_values(helm, component)
    original_content = {}
    for key, value in template_values.items():
        if "metadata" in value and "name" in value["metadata"]:
            release_name = value["metadata"]["name"]
            match = re.search(f"{component}-(.*)", release_name)
            if match:
                release_number = match.group(1)
                break
    if release_number is None:
        print("No release number found in template values.")
        return False
    for root, dirs, files in os.walk(f"{settings.charts_path}/{component}"):
        for file in files:
            if file.endswith(".yaml"):
                file_path = os.path.join(root, file)
                with open(file_path, "r") as f:
                    original_content[file_path] = f.read()
    update_local_charts(f"{settings.charts_path}/{component}", template_values)
    local_template_values = _get_local_template_values(
        env, helm, component, release_number
    )
    for key, value in template_values.items():
        if value == local_template_values[key]:
            continue
        else:
            print(f"Values for {key} are not equal in {component}.")
            print(f"Local: {local_template_values[key]}")
            print("")
            print(f"Remote: {value}")
            print("")
            # reset_charts(settings.charts_path, original_content)
            return False
    # reset_charts(settings.charts_path, original_content)
    return True


def replace_all(obj: Union[Dict[str, Any], List[Any], str], old: str, new: str) -> Any:
    if isinstance(obj, dict):
        return {k: replace_all(v, old, new) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [replace_all(element, old, new) for element in obj]
    elif isinstance(obj, str):
        return obj.replace(old, new)
    else:
        return obj


def _get_chart_status(env: str) -> None:
    helm = Helm(env)
    components = get_all_chart_components()
    components = [
        component
        for component in components
        if component not in chart_version_exclusions
    ]
    formatted_chart_status = []
    print("Checking chart status...")
    size = len(components)
    with ThreadPoolExecutor(max_workers=size) as executor:
        futures = {
            executor.submit(check_chart_status, helm, env, component): component
            for component in components
        }
        results = {}
        for future in as_completed(futures):
            component = futures[future]
            try:
                status = future.result()
            except Exception as exc:
                print(f"{component} generated an exception: {exc}")
            else:
                results[component] = status

    for component in components:
        if results.get(component, False):
            formatted_chart_status.append([component, colored("Up to date", "green")])
        else:
            formatted_chart_status.append(
                [component, colored("Not up to date", "yellow")]
            )

    headers = ["COMPONENT_NAME", "STATUS"]
    formatted_string = tabulate.tabulate(
        formatted_chart_status, headers, tablefmt="plain"
    )

    print(formatted_string)


class Aws(Command):
    available_commands = [
        "plan",
        "apply",
        "refresh",
        "destroy",
        "killserver",
        "versions",
        "assumerole",
        "charts",
    ]

    def start(self) -> None:
        _validate_args(self.args, Aws.available_commands)

        if self.args.no_deploy:
            self.args.components = []

        if self.args.subcommand == "killserver":
            _kill_server(self.args.env)

        elif self.args.subcommand == "assumerole":
            _assume_role(self.args.env)

        elif self.args.subcommand == "versions":
            _get_container_versions(self.args.env)

        elif self.args.subcommand == "charts":
            _get_chart_status(self.args.env)

        else:
            _call_terraform_on_env(
                self.args.subcommand,
                self.args.env,
                self.args.skip_terraform,
                self.args.only_terraform,
                self.args.tfvar,
            )

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = "Script for verifying an environment on amazon"
        parser.formatter_class = RawTextHelpFormatter
        parser.epilog = """Examples:
        $ {prog} plan <env> # Check inconsistensies between environment-description and running environment <env>.
        $ {prog} destroy <env> # Removes all services in the environment <env>. Needs an additional yes-answer.
        $ {prog} refresh <env> # Updates local cache of the running state in <env>.
        $ {prog} apply <env> # Make environment <env> apply the description. Verify that all services are running, create non-existing services, and start non-running services.
        $ {prog} apply <env> <comp_a> <comp_b> # In addition to apply, make sure an initial deployment of <comp_a> and <comp_b> are done.
        $ {prog} apply <env> -n # Don't do any deploys of new components.
        $ {prog} versions <env> # List the container versions for all servers.
        $ {prog} versions <env> -w # Add the latest commit message and date to the list.
        $ {prog} versions <env> -r # Show the date of the current release for each server.
        """.format(prog=parser.prog)

        parser.add_argument(
            "subcommand",
            help="|".join(Aws.available_commands),
            choices=Aws.available_commands,
        )
        parser.add_argument("env", help="environment", choices=env_folders())
        parser.add_argument(
            "components",
            default=["all"],
            nargs="*",
            help="List of one or more components which haven't been been deployed before in this "
            "environment and thus should have an initial deployment. Default is deploy of all components. Use --no-deploy to omit deployment.",
        )
        (
            parser.add_argument(
                "-n",
                "--no-deploy",
                help="Don't deploy new components in environment",
                action="store_true",
            ),
        )
        (
            parser.add_argument(
                "-w",
                "--with-commit-message",
                help="Only used for {prog} versions <env>.".format(prog=parser.prog),
                action="store_true",
            ),
        )
        parser.add_argument(
            "--skip-terraform",
            "-s",
            help="Skip terraform execution for {prog} apply <env>.\n"
            "Useful for debugging commands ran after terraform apply.".format(
                prog=parser.prog
            ),
            action="store_true",
        )
        parser.add_argument(
            "--only-terraform",
            "-t",
            help="Execute only terraform.\n"
            "Useful for terraform applying without waiting for other operations.",
            action="store_true",
        )
        parser.add_argument(
            "-r",
            "--release-date",
            help="Only used for {prog} versions <env>. This takes precedence over '-w'.".format(
                prog=parser.prog
            ),
            action="store_false",
        )
        parser.add_argument(
            "-e",
            "--tfvar",
            action="append",
            help="Pass some variable to terraform.",
            nargs="?",
        )

    @staticmethod
    def help() -> str:
        return "AWS related commands"
