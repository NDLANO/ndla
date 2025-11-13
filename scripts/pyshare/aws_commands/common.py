import datetime
import multiprocessing.dummy
import re
import shlex
from subprocess import call
from typing import Any, Tuple

from termcolor import colored

from .. import ndla_settings as settings
from .. import terraform_utils
from ..Terraform import TerraformOutput
from ..database import Database
from ..ndla_boto3 import AWSClient
from ..ndla_utils import (
    milestone_message,
    fail_with_message,
    warning_message,
    error_message,
    cd,
    info_message,
    confirm,
    environment_is_correctly_set_up,
)
from ..ssh_utils import PortForward


def get_name_tag(tags: list[dict[str, str]]) -> str | None:
    tagdict = dict([(x["Key"], x["Value"]) for x in tags or []])
    return tagdict.get("Name")


def initialize_local_state(env_name: str) -> None:
    for path in terraform_utils.terraform_env_dirs(env_name):
        terraform_utils.initialize_terraform(path)


def call_terraform_on_env(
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
        if not confirm(f"Do you really want to alter {env_name}?", default=False):
            milestone_message(f"Aborted altering of {env_name}")
            return

    with AWSClient(env_name) as client:
        initialize_local_state(env_name)

        if skip_terraform:
            warning_message("Skipping terraform execution...")
        else:
            call_terraform_for_all_states(command, env_name, tfenvs)

        if command == "apply" and not only_terraform:
            prepare_databases(env_name)
        print_accountinfo(client, env_name)
        milestone_message("Time: {}".format(datetime.datetime.now().time().isoformat()))


def call_terraform_for_all_states(
    command: str, env_name: str, tfenvs: list[str]
) -> None:
    for path in terraform_utils.terraform_env_dirs(env_name):
        with cd(path, verbose=True):
            if command == "init":
                call(shlex.split("terraform init -reconfigure"))

            call(shlex.split("terraform get"))

            variable_command = "".join([f" -var {var}" for var in tfenvs or []])
            built_command = f"terraform {command}{variable_command}"

            return_code = call(shlex.split(built_command))
            if return_code != 0:
                fail_with_message("Terraform terminated with non-zero exit-code.")


def print_accountinfo(aws_client: AWSClient, env_name: str) -> None:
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
                colored(get_name_tag(vpc.get("Tags")) or "", "cyan"),
                vpc.get("VpcId"),
            )
            for vpc in vpcs.get("Vpcs")
        )
    )


def prepare_database(
    env_name__db_name__db_details: Tuple[str, str, dict[str, Any]],
) -> None:
    env_name, db_name, db_details = env_name__db_name__db_details

    user_password = db_details["user_password"]
    component_name = db_name

    info_message(f"Preparing database for '{component_name}'")

    db_host = re.sub(r":\d+$", "", db_details["host"])  # strip port from hostname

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

        milestone_message(f"Database initialized or updated for {db_name}")


def prepare_databases(env_name: str) -> list[tuple[Any, ...]]:
    info_message("Preparing databases", bold=True)
    databases = TerraformOutput(env_name).databases()

    dbs_with_env = list(map(lambda x: (env_name,) + x, databases.items()))
    with multiprocessing.dummy.Pool(len(databases)) as p:
        db_properties = p.map(prepare_database, dbs_with_env)

    return list(filter(lambda x: x is not None, db_properties))
