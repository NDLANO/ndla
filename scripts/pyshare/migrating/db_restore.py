import os
import subprocess
import time
from shutil import which
from typing import List, Dict, Any
from argparse import Namespace, ArgumentParser

from termcolor import colored

from ..command import Command
from .db_util import (
    get_db_connection,
    db_schema_lock,
    db_schema_unlock,
    _get_db_secrets,
    DBSecret,
)
from .. import ndla_settings as settings
from ..ndla_utils import (
    milestone_message,
    warning_message,
    info_message,
    confirm,
    fail_with_message,
)

from ..ssh_utils import DbTunnel


def _get_schemas_to_delete(backup_schemas: List[str], keep: int) -> List[str]:
    backups: Dict[int, List[str]] = {}
    for bschema in backup_schemas:
        if len(bschema) > 0:
            ts = int(bschema.split("_")[-1])
            backups[ts] = backups.get(ts, []) + [bschema]

    keys_to_keep = list(backups.keys())
    keys_to_keep.sort()
    keys_to_delete = keys_to_keep[:-keep]
    schemas_to_delete = []
    for s in keys_to_delete:
        schemas_to_delete.extend(backups.get(s, []))
    return schemas_to_delete


class RestoreDB(Command):
    def __init__(
        self,
        args: Namespace,
        dump_path: str | None = None,
        component_name: str | None = None,
        to_env: str | None = None,
        to_db_secrets: dict[str, DBSecret] | None = None,
    ):
        super().__init__(args)
        self.to_env = to_env or self.args.to_environment or settings.local_environment
        self.component_name = component_name or self.args.component
        self.dump_path = dump_path or self.args.filename
        self.to_db_secrets: dict[str, DBSecret] = to_db_secrets or {}

    @staticmethod
    def help() -> str:
        return "Restores a local dump file to database"

    def delete_old_backups(self, cursor: Any, schema: str, keep: int = 2) -> None:
        cursor.execute(
            "SELECT schema_name from information_schema.schemata where schema_name like '{}%_backup_%';".format(
                schema
            )
        )
        backup_schemas = [x[0] for x in cursor.fetchall()]
        schemas_to_delete = _get_schemas_to_delete(backup_schemas, keep)

        if len(schemas_to_delete) < 1:
            return

        if not self.args.yes:
            info_message(
                f"Found {len(backup_schemas)} backup-schemas (RED to be deleted):"
            )
            for s in backup_schemas:
                color = "green" if s not in schemas_to_delete else "red"
                print(colored(f"\t'{s}'", color))

            if not confirm(
                "Would you like to delete all the red backups in the list?",
                default=True,
            ):
                warning_message("Backups will be left alone.")
                return

        for to_delete in schemas_to_delete:
            info_message(f"Deleting old schema backup: {to_delete}")
            cursor.execute(f"DROP SCHEMA IF EXISTS {to_delete} CASCADE")

    def __rename_conflicting_tables(
        self, con: Any, cur: Any, db: str, schema: str
    ) -> None:
        cur.execute(
            """
            SELECT schema_name
            FROM information_schema.schemata
            WHERE schema_name = '{}'
            OR (schema_name like '{}_%' AND schema_name not like '{}%_backup%');
            """.format(schema, schema, schema)
        )
        conflict_schemas = cur.fetchall()

        backup_time = int(time.time())

        for conflict_schema_tuple in conflict_schemas:
            conflict_schema = conflict_schema_tuple[0]
            warning_message(f"Found {conflict_schema} in database '{db}' already.")
            if not self.args.yes:
                if not confirm(
                    "Would you like to rename existing schema and proceed with restore?",
                    default=False,
                ):
                    fail_with_message("Quitting...")

            new_schema_name = f"{conflict_schema}_backup_{backup_time}"
            info_message(
                f"Renaming old schema '{conflict_schema}' to '{new_schema_name}"
            )
            cur.execute(
                "ALTER SCHEMA {old_schema_name} " "RENAME TO {new_schema_name};".format(
                    old_schema_name=conflict_schema, new_schema_name=new_schema_name
                )
            )
            con.commit()

    def restore_db(
        self,
        host: str,
        port: int,
        db: str,
        schema: str,
        username: str,
        password: str,
        dump_path: str,
        api_user: str,
    ) -> None:
        con, cur = get_db_connection(host, port, db, username, password)
        self.__rename_conflicting_tables(con, cur, db, schema)

        milestone_message(
            f"Starting restore of dump '{dump_path}' to database '{db}' in '{host}:{port}'"
        )
        os.environ["PGPASSWORD"] = password

        cmd = (
            "pg_restore --no-password --host {host} "
            "--username {username} --dbname {db_name} --port {port} --no-acl --no-owner {dump_filename}".format(
                host=host,
                username=username,
                db_name=db,
                port=port,
                dump_filename=dump_path,
            )
        )

        popen = subprocess.Popen(cmd, shell=True)
        popen.wait()

        exit_code = popen.returncode

        if exit_code == 0:
            milestone_message(
                f"Sucessfully restored schema '{schema}' to database '{db}'!"
            )
        else:
            warning_message(
                f"pg_restore exited with a non-zero exit code({exit_code}). \n"
                f"This is *probably* harmless, but please look at the above output and the database before moving on."
            )

        cur.execute(
            "GRANT USAGE ON SCHEMA {schema_name} TO {user_name};".format(
                schema_name=schema, user_name=api_user
            )
        )
        cur.execute(
            "GRANT CREATE ON SCHEMA {schema_name} to {user_name};".format(
                schema_name=schema, user_name=api_user
            )
        )

        self.delete_old_backups(cur, schema)

        con.commit()

    def start(self) -> None:
        if len([x for x in ["pg_dump", "pg_restore"] if which(x) is None]) > 1:
            fail_with_message(
                "The migrate db command requires 'pg_dump' and 'pg_restore'."
            )

        # The db secrets can be passed from outside if used from another script
        if not self.to_db_secrets:
            self.to_db_secrets = _get_db_secrets([self.component_name], self.to_env)

        db_secrets = self.to_db_secrets.get(self.component_name)

        if not db_secrets:
            raise Exception(
                f"Could not find database secrets for component: '{self.component_name}'."
            )

        with DbTunnel(self.to_env, "local", db_secrets) as tunnel:
            self.restore_db(
                tunnel.local_bind_address,
                tunnel.local_bind_port,
                db_secrets.database,
                db_secrets.schema,
                db_secrets.master_username,
                db_secrets.master_password,
                self.dump_path,
                db_secrets.api_username,
            )

            if self.args.locked_state:
                db_schema_lock(
                    tunnel.local_bind_address,
                    tunnel.local_bind_port,
                    db_secrets.database,
                    db_secrets.schema,
                    db_secrets.master_username,
                    db_secrets.master_password,
                    db_secrets.api_username,
                )
            else:
                db_schema_unlock(
                    tunnel.local_bind_address,
                    tunnel.local_bind_port,
                    db_secrets.database,
                    db_secrets.schema,
                    db_secrets.master_username,
                    db_secrets.master_password,
                    db_secrets.api_username,
                )

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = RestoreDB.help()
        parser.add_argument(
            "component",
            help="Name of component to restore database to. Used to derive database "
            "secrets in non-local environment.",
        )
        parser.add_argument("filename", help="Dump filename to restore from.")
        parser.add_argument(
            "to_environment",
            help="Environment to restore the database in, assumes local if no environment is specified.",
            nargs="?",
        )
        parser.add_argument(
            "--yes",
            "-y",
            action="store_true",
            help="Skip interactive checks to make sure you know what you are doing.",
        )
        parser.add_argument(
            "--locked-state",
            "-l",
            action="store_true",
            help="Will leave the tables in a locked state after restore."
            "If specified schemas will be locked until '$ ndla migrate lock ...' has been ran",
        )
