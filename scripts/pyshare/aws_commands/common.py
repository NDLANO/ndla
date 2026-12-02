import datetime
import multiprocessing.dummy
import re
from subprocess import call
from typing import Any, Tuple

from termcolor import colored

from .. import ndla_settings as settings
from .. import tofu_utils
from ..OpenTofu import TofuOutput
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


def validate_units(env_name: str, units: list[str]) -> None:
    all_units = tofu_utils.stack_units(env_name)
    unknown = [unit for unit in units if unit not in all_units]
    if unknown:
        fail_with_message(
            f"Unknown units for {env_name}: {', '.join(unknown)}. "
            f"Valid units are: {', '.join(all_units)}"
        )


def call_tofu_on_env(
    command: str,
    env_name: str,
    skip_tofu: bool = False,
    only_tofu: bool = False,
    tfenvs: list[str] | None = None,
    units: list[str] | None = None,
    auto_approve: bool = False,
) -> None:
    if tfenvs is None:
        tfenvs = []

    if not environment_is_correctly_set_up():
        error_message("Environment is not correctly set up. Bailing out")
        return

    if units:
        validate_units(env_name, units)

    if env_name == settings.production_environment and command in ["apply"]:
        if not confirm(f"Do you really want to alter {env_name}?", default=False):
            milestone_message(f"Aborted altering of {env_name}")
            return

    with AWSClient(env_name) as client:
        if skip_tofu:
            warning_message("Skipping OpenTofu execution...")
        else:
            call_tofu_for_units(command, env_name, units, tfenvs, auto_approve)

        if command == "apply" and not only_tofu and (not units or "aws" in units):
            prepare_databases(env_name)
        print_accountinfo(client, env_name)
        milestone_message("Time: {}".format(datetime.datetime.now().time().isoformat()))


def call_tofu_for_units(
    command: str,
    env_name: str,
    units: list[str] | None,
    tfenvs: list[str],
    auto_approve: bool = False,
) -> None:
    """Run the command in the given units, or in every unit if none are given."""
    args = ["terragrunt", "run", "--all", "--fail-fast"]
    if command in ["apply", "destroy"] and not auto_approve:
        args.append("--no-auto-approve")
    for unit in units or []:
        args += ["--filter", unit]

    args += ["--", command]
    if command == "init":
        args.append("-reconfigure")
    for var in tfenvs:
        args += ["-var", var]

    with cd(tofu_utils.tofu_base_dir(env_name), verbose=True):
        if call(args) != 0:
            fail_with_message("OpenTofu terminated with non-zero exit-code.")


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
    databases = TofuOutput(env_name).databases()

    dbs_with_env = list(map(lambda x: (env_name,) + x, databases.items()))
    with multiprocessing.dummy.Pool(len(databases)) as p:
        db_properties = p.map(prepare_database, dbs_with_env)

    return list(filter(lambda x: x is not None, db_properties))
