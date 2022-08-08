import json
import os
import math
from ruamel import yaml

from .MigrateCommand import MigrateCommand
from ..ndla_settings import auth0_config_file
from ..ndla_utils import info_message, warning_message, error_message
from ..auth0.Auth0 import Auth0


def get_all_tenants():
    with open(auth0_config_file, "r") as f:
        return yaml.safe_load(f)["tenants"]

def get_client_from_env(env) -> Auth0:
    tenant = get_all_tenants()[env]
    base_url, management_audience = tenant["base_url"], tenant["management_audience"]
    return Auth0(management_audience, base_url, env)

class MigrateUsers(MigrateCommand):
    from_env = None
    to_env = None
    dump_cli = None
    upload_cli = None
    dry_run = False

    def start(self):
        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment
        self.dry_run = self.args.dry_run
        self.dump_cli = get_client_from_env(self.from_env)
        self.upload_cli = get_client_from_env(self.to_env)

        if self.to_env == "prod":
            error_message("Never import to prod!")
            return
        if self.to_env == self.from_env:
            warning_message("WYD? Makes no sense!")
            return

        self.migrate_users()

    def migrate_users(self):
        info_message("Migrating users")
        from_users = self.get_all_users()
        for user in from_users:
            name = user["name"]
            ndla_id = user["app_metadata"]["ndla_id"]
            email = user["email"]
            target_user = self.upload_cli.users.get_user_by_email({"email": email})
            if len(target_user) > 0:
                user_data = {
                    "app_metadata": {
                        "ndla_id": ndla_id
                    }
                }
                user_id = target_user[0]["user_id"]
                info_message(f"Updating user {name}")
                if not self.dry_run:
                    self.upload_cli.users.update(user_id, user_data)

    def get_all_users(self):
        query = "app_metadata.permissions:\"drafts:write\""
        first_page = self.dump_cli.users.search_users(query, include_totals=True, page=0)
        total_count, length = first_page["total"], first_page["length"]
        users = first_page["users"]
        pages = math.ceil(total_count/length)
        for p in range(1, pages + 2):
            results = self.dump_cli.users.search_users(query, include_totals=True, page=p)
            u = results["users"]
            users.extend(u)
        return users


    @staticmethod
    def help():
        return "Migrate Autn0 user ndla-ids between environments"

    @staticmethod
    def add_args(parser):
        parser.description = MigrateUsers.help()
        parser.add_argument("from_environment", help="Environment to get users from.")
        parser.add_argument("to_environment", help="Environment to update users in.")
        parser.add_argument("--dry-run",
                            "-d",
                            help="Dry run. Do not update users in to_environment.", action="store_true")

    @staticmethod
    def completion():
        return (
            env_folders(),
            env_folders()
        )
