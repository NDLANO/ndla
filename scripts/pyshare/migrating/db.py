import argparse
import os
import shutil
import subprocess
import tempfile
import time
from argparse import Namespace
from shutil import which
from typing import Tuple

from .db_restore import RestoreDB
from .db_util import (
    _get_owners_in_schema,
    _get_db_secrets,
    get_schemas_in_database,
    DBSecret,
)
from .. import ndla_settings as settings
from ..command import Command
from ..ndla_utils import cd
from ..ndla_utils import (
    get_all_local_components,
    milestone_message,
    info_message,
    confirm,
    fail_with_message,
    env_folders,
)
from ..ssh_utils import DbTunnel


class MigrateDB(Command):
    @staticmethod
    def help() -> str:
        return (
            "Dumps database to local, connects and restores dumped databases to new env"
        )

    def __init__(self, args: Namespace):
        super().__init__(args)

        self.from_env: str = self.args.from_environment
        self.to_env: str = self.args.to_environment
        self.from_db_secrets: dict[str, DBSecret] = {}
        self.to_db_secrets: dict[str, DBSecret] = {}
        self.dumps_to_restore: list[tuple[str, str]] = []

    tmp_dir: str | None = None

    @staticmethod
    def dump_db(
        host: str, port: int, db: str, schema: str, username: str, password: str
    ) -> str:
        milestone_message(f"Starting dump of {schema}@{db} - {host}:{port}")

        schemas = get_schemas_in_database(host, port, db, schema, username, password)
        schema_string = " ".join([f"-n {s}" for s in schemas])

        os.environ["PGPASSWORD"] = password
        filename = "{}-{}.dump".format(db, int(time.time()))
        info_message("\rBacking up {db} to {fn}\r".format(db=db, fn=filename))
        with open(filename, "wb") as f:
            cmd = "pg_dump -Fc -h localhost -U {username} {schema_string} {database} -p {port}".format(
                username=username, schema_string=schema_string, port=port, database=db
            )

            popen = subprocess.Popen(cmd, stdout=f, shell=True)
            popen.wait()
            f.flush()
        return filename

    @staticmethod
    def __user_to_dump_with(
        host: str,
        port: int,
        db: str,
        schema: str,
        master_user: str,
        master_password: str,
        *other_credentials: Tuple[str, str],
    ) -> Tuple[str, str] | None:
        owners = _get_owners_in_schema(
            host, port, db, schema, master_user, master_password
        )

        if len(owners) > 1:
            fail_with_message(
                "Something is wrong, multiple owners of tables in schema (Owners were {owners}).\n"
                "Consider unlocking schema first.".format(owners=", ".join(set(owners)))
            )
        elif len(owners) != 1:
            fail_with_message(
                "Could not find owners of tables in schema '{}'.".format(schema)
            )
        else:
            owner = list(owners)[0]

            all_credentials = [(master_user, master_password), *other_credentials]

            for username, password in all_credentials:
                if username in owners:
                    return username, password
            fail_with_message(
                f"Could not find credentials for owner '{owner}', of tables in schema '{schema}'."
            )
        return None

    def start(self) -> None:
        components_to_migrate = list(
            filter(lambda x: x in get_all_local_components(), self.args.component)
        )

        if len([x for x in ["pg_dump", "pg_restore"] if which(x) is None]) > 1:
            fail_with_message(
                "The migrate db command requires 'pg_dump' and 'pg_restore'."
            )

        if self.from_env == self.to_env:
            fail_with_message(
                "Cannot migrate to same environment as you are migrating from."
            )
        if self.from_env == settings.local_environment:
            fail_with_message("Migrating from local databases are not supported.")

        info_message(
            "Backing up databases of components '{}' in env: '{}' to local folder...".format(
                ", ".join(components_to_migrate), self.from_env
            ),
            bold=True,
        )
        if not self.args.yes:
            if not confirm("Are you sure you want to proceed?", default=False):
                return

        self.tmp_dir = tempfile.mkdtemp(prefix="ndla_database_dumps_")
        info_message(f"Using local temporary directory: '{self.tmp_dir}'")

        self.from_db_secrets = _get_db_secrets(components_to_migrate, self.from_env)
        self.dumps_to_restore = []

        with cd(self.tmp_dir) as tmpPath:
            for component in components_to_migrate:
                db_secrets = self.from_db_secrets.get(component)
                if not db_secrets:
                    continue

                with DbTunnel(self.from_env, component, db_secrets) as tunnel:
                    dump_credentials = self.__user_to_dump_with(
                        tunnel.local_bind_address,
                        tunnel.local_bind_port,
                        db_secrets.database,
                        db_secrets.schema,
                        db_secrets.master_username,
                        db_secrets.master_password,
                        (db_secrets.api_username, db_secrets.api_password),
                    )

                    if not dump_credentials:
                        continue

                    dump_filename = self.dump_db(
                        tunnel.local_bind_address,
                        tunnel.local_bind_port,
                        db_secrets.database,
                        db_secrets.schema,
                        dump_credentials[0],
                        dump_credentials[1],
                    )

                    self.dumps_to_restore.append(
                        (component, os.path.join(tmpPath.path, dump_filename))
                    )

            self.to_db_secrets = _get_db_secrets(components_to_migrate, self.to_env)

            if not self.args.skip_restore:
                info_message(
                    f"Restoring dumps from temporary directory '{self.tmp_dir}'"
                )
                for component_name, dump_path in self.dumps_to_restore:
                    restore_cmd = RestoreDB(
                        args=self.args,
                        dump_path=dump_path,
                        component_name=component_name,
                        to_env=self.to_env,
                    )
                    restore_cmd.start()

        self.cleanup()
        return

    def cleanup(self) -> None:
        if self.args.no_cleanup:
            return

        if self.tmp_dir and os.path.exists(self.tmp_dir):
            shutil.rmtree(self.tmp_dir)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = MigrateDB.help()
        from_env_arg = parser.add_argument(
            "from_environment", help="Environment to dump database from."
        )
        from_env_arg.completer = lambda **kwargs: env_folders(include_local=False)  # type: ignore[attr-defined]
        to_env_arg = parser.add_argument(
            "to_environment", help="Environment to restore the database in."
        )
        to_env_arg.completer = lambda **kwargs: env_folders(include_local=True)  # type: ignore[attr-defined]

        parser.add_argument(
            "-c",
            "--component",
            help="Name of component to migrate database for. Can be specified multiple times.",
            action="append",
        )
        parser.add_argument(
            "--yes",
            "-y",
            action="store_true",
            help="Skip interactive checks to make sure you know what you are doing.\n"
            "It is recommended that Christian does not use this :)",
        )
        parser.add_argument(
            "--no-cleanup",
            "-n",
            action="store_true",
            help="Skip cleaning up the temporary files after dumping database.\n"
            "Useful in cases where you want to use the database dumps somewhere else.",
        )
        parser.add_argument(
            "--skip-restore",
            "-s",
            action="store_true",
            help="Just dump the database to a local temporary directory.\n"
            "Useless without --no-cleanup .",
        )
        parser.add_argument(
            "--locked-state",
            "-l",
            action="store_true",
            help="Will leave the tables in a locked state after restore."
            "If specified schemas will be locked until '$ ndla migrate lock ...' has been ran",
        )
