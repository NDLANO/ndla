import argparse

from .. import ndla_settings as settings
from ..command import Command
from ..ndla_utils import (
    confirm,
    fail_with_message,
    get_all_db_components,
    warning_message,
)
from ..ssh_utils import DbTunnel
from .db_util import (
    DBSecret,
    _get_component_db_secrets,
    db_schema_lock,
    db_schema_unlock,
)


class DbLockCommand(Command):
    @staticmethod
    def help() -> str:
        return "Locks databases for components in specified environment"

    env: str

    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.db_secrets: dict[str, DBSecret] = {}
        self.env = self.args.environment

    def start(self) -> None:
        if self.env == settings.local_environment:
            fail_with_message(
                "Locking database for local environment is not supported..."
            )
        components_to_lock = list(
            filter(lambda x: x in get_all_db_components(), self.args.component)
        )
        will_lock = self.args.only_lock or not self.args.only_unlock
        will_unlock = self.args.only_unlock or not self.args.only_lock
        if will_lock:
            warning_message(
                "Locking databases for components in '{}': '{}'.".format(
                    self.args.environment, "', '".join(components_to_lock)
                )
            )
        self.db_secrets = self.__get_db_secrets(components_to_lock)
        if self.args.yes or confirm("Are you sure you want to proceed?", default=False):
            if will_lock:
                for component_to_lock_for in components_to_lock:
                    db_secrets = self.db_secrets.get(component_to_lock_for)
                    if not db_secrets:
                        warning_message(
                            f"No database secrets found for '{component_to_lock_for}'."
                        )
                        continue
                    with DbTunnel(
                        self.env, component_to_lock_for, db_secrets
                    ) as tunnel:
                        db_schema_lock(
                            tunnel.local_bind_address,
                            tunnel.local_bind_port,
                            db_secrets.database,
                            db_secrets.schema,
                            db_secrets.master_username,
                            db_secrets.master_password,
                            db_secrets.api_username,
                        )

                # Wait for a keypress if unlocking as well
                if will_unlock:
                    input("Waiting for keypress to unlock...")

            if will_unlock:
                for component_to_unlock_for in components_to_lock:
                    db_secrets = self.db_secrets.get(component_to_unlock_for)
                    if not db_secrets:
                        warning_message(
                            f"No database secrets found for '{component_to_unlock_for}'."
                        )
                        continue
                    with DbTunnel(
                        self.env, component_to_unlock_for, db_secrets
                    ) as tunnel:
                        db_schema_unlock(
                            tunnel.local_bind_address,
                            tunnel.local_bind_port,
                            db_secrets.database,
                            db_secrets.schema,
                            db_secrets.master_username,
                            db_secrets.master_password,
                            db_secrets.api_username,
                        )

    def __get_db_secrets(self, components: list[str]) -> dict[str, DBSecret]:
        d: dict[str, DBSecret] = {}
        for c in components:
            secret = _get_component_db_secrets(self.env, c)
            if secret:
                d[c] = secret
        return d

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = DbLockCommand.help()
        parser.add_argument("environment", help="Environment to lock the database in.")
        parser.add_argument(
            "-c",
            "--component",
            help="Name of component to lock database for. Can be specified multiple times.",
            action="append",
        )
        parser.add_argument(
            "--yes",
            "-y",
            action="store_true",
            help="Skip interactive check to make sure you know what you are doing.",
        )

        group = parser.add_mutually_exclusive_group(required=False)
        group.add_argument(
            "--only-lock",
            "-l",
            action="store_true",
            help="Used to just lock databases and exit, rather than wait for keypress to unlock.",
        )
        group.add_argument(
            "--only-unlock",
            "-u",
            action="store_true",
            help="Used to just unlock databases locked with --only-lock, or after a failed unlock.",
        )
