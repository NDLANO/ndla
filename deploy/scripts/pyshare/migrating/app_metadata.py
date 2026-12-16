import argparse
import math
from typing import Any, cast

from ruamel.yaml.main import YAML

from ..auth0.Auth0 import Auth0
from ..auth0.internal.users_models import EmailUser
from ..command import Command
from ..ndla_settings import auth0_config_file
from ..ndla_utils import info_message


def get_all_tenants() -> dict[str, dict[str, str]]:
    with open(auth0_config_file, "r") as f:
        yaml = YAML(typ="safe", pure=True)
        return cast(dict[str, dict[str, str]], yaml.load(f)["tenants"])


def get_client_from_env(env: str) -> Auth0:
    tenant = get_all_tenants()[env]
    base_url, management_audience = tenant["base_url"], tenant["management_audience"]
    return Auth0(management_audience, base_url, env)


class MigrateAppMetadata(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.env = self.args.environment
        self.dry_run = self.args.dry_run
        self.cli = get_client_from_env(self.env)

    def start(self) -> None:
        self.migrate_app_metadata()

    def migrate_app_metadata(self) -> None:
        info_message("Running app_metadata migrations")
        users = self.get_all_users()
        for user in users:
            name = user.name
            email = user.email
            target_user = self.cli.users.get_user_by_email({"email": email})

            if len(target_user) != 1:
                continue

            user_id = target_user[0].user_id
            info_message(f"Migrating user {name}")
            if not self.dry_run:
                data = self.new_metadata()
                self.cli.users.update(user_id, data)

    def new_metadata(self) -> dict[Any, Any]:
        return {"app_metadata": {"isOrWasEdUser": True}}

    def get_all_users(self) -> list[EmailUser]:
        query = 'app_metadata.permissions:"drafts:write" or app_metadata.roles:"drafts:write"'
        first_page = self.cli.users.search_users(query, page=0)
        total_count, length = first_page.total, first_page.length
        users: list[EmailUser] = first_page.users
        pages = math.ceil(total_count / length)
        for p in range(1, pages + 2):
            results = self.cli.users.search_users(query, page=p)
            u = results.users
            users.extend(u)
        return users

    @staticmethod
    def help() -> str:
        return "Migrate Auth0 user ndla-ids between environments"

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = MigrateAppMetadata.help()
        parser.add_argument(
            "environment", help="Environment to migrate app_metadata in."
        )
        parser.add_argument(
            "--dry-run",
            "-d",
            help="Dry run. Do not update users in to_environment.",
            action="store_true",
        )
