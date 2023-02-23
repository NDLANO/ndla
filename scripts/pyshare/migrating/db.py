import os
import shutil
import subprocess
import tempfile
import time
from shutil import which
from typing import List, Dict

from termcolor import colored

from .MigrateCommand import MigrateCommand
from .db_restore import RestoreDB
from .db_util import get_db_connection, _get_owners_in_schema, _get_db_secrets
from .. import ndla_settings as settings
from ..ndla_utils import cd
from ..ndla_utils import get_all_local_components, milestone_message, warning_message, info_message, confirm, \
    fail_with_message, env_folders
from ..ssh_utils import DbTunnel


class MigrateDB(MigrateCommand):
    @staticmethod
    def help():
        return "Dumps database to local, connects and restores dumped databases to new env"

    from_env = None
    to_env = None
    tmp_dir = None
    from_db_secrets = {}
    to_db_secrets = {}
    dumps_to_restore = []

    def get_schemas(self, host, port, db, schema, username, password) -> List[str]:
        if schema != 'taxonomy_api':
            return [schema]

        con, cur = get_db_connection(host, port, db, username, password)
        cur.execute("SELECT schema_name from information_schema.schemata;")

        schemas = []

        for s in cur.fetchall():
            if s[0].startswith(schema) and not s[0].startswith(f'{schema}_backup'):
                schemas.append(s[0])

        return schemas

    def dump_db(self, host, port, db, schema, username, password):
        milestone_message(f"Starting dump of {schema}@{db} - {host}:{port}")

        schemas = self.get_schemas(host, port, db, schema, username, password)
        schema_string = " ".join([f"-n {s}" for s in schemas])

        os.environ["PGPASSWORD"] = password
        filename = '{}-{}.dump'.format(db, int(time.time()))
        info_message("\rBacking up {db} to {fn}\r".format(db=db, fn=filename))
        with open(filename, 'wb') as f:
            cmd = 'pg_dump -Fc -h localhost -U {username} {schema_string} {database} -p {port}' \
                .format(username=username, schema_string=schema_string, port=port, database=db)

            popen = subprocess.Popen(cmd, stdout=f, shell=True)
            popen.wait()
            f.flush()
        return filename

    def __get_schemas_to_delete(self, backup_schemas: List[str], keep: int) -> List[str]:
        backups: Dict[int, List[str]] = {}
        for bschema in backup_schemas:
            if len(bschema) > 0:
                ts = int(bschema.split('_')[-1])
                backups[ts] = backups.get(ts, []) + [bschema]

        keys_to_keep = list(backups.keys())
        keys_to_keep.sort()
        keys_to_delete = keys_to_keep[:-keep]
        schemas_to_delete = []
        for s in keys_to_delete:
            schemas_to_delete.extend(backups.get(s, []))
        return schemas_to_delete

    def delete_old_backups(self, cursor, schema, keep=2):
        cursor.execute(
            "SELECT schema_name from information_schema.schemata where schema_name like '{}%_backup_%';".format(schema))
        backup_schemas = [x[0] for x in cursor.fetchall()]
        schemas_to_delete = self.__get_schemas_to_delete(backup_schemas, keep)

        if len(schemas_to_delete) < 1:
            return

        if not self.args.yes:
            info_message(f"Found {len(backup_schemas)} backup-schemas (RED to be deleted):")
            for s in backup_schemas:
                color = "green" if s not in schemas_to_delete else "red"
                print(colored(f"\t'{s}'", color))

            if not confirm(f"Would you like to delete all the red backups in the list?", default=True):
                warning_message("Backups will be left alone.")
                return

        for to_delete in schemas_to_delete:
            info_message(f"Deleting old schema backup: {to_delete}")
            cursor.execute(f"DROP SCHEMA IF EXISTS {to_delete} CASCADE")

    def __rename_conflicting_tables(self, con, cur, db, schema):
        cur.execute("""
            SELECT schema_name
            FROM information_schema.schemata
            WHERE schema_name = '{}'
            OR (schema_name like '{}_%' AND schema_name not like '{}%_backup%');
            """.format(schema, schema, schema))
        conflict_schemas = cur.fetchall()

        backup_time = int(time.time())

        for conflict_schema_tuple in conflict_schemas:
            conflict_schema = conflict_schema_tuple[0]
            warning_message(f"Found {conflict_schema} in database '{db}' already.")
            if not self.args.yes:
                if not confirm("Would you like to rename existing schema and proceed with restore?", default=False):
                    fail_with_message("Quitting...")

            new_schema_name = f"{conflict_schema}_backup_{backup_time}"
            info_message(f"Renaming old schema '{conflict_schema}' to '{new_schema_name}")
            cur.execute(f"ALTER SCHEMA {conflict_schema} RENAME TO {new_schema_name};")
            con.commit()

    def restore_db(self, host, port, db, schema, username, password, dump_path, api_user):
        con, cur = get_db_connection(host, port, db, username, password)
        self.__rename_conflicting_tables(con, cur, db, schema)

        milestone_message(f"Starting restore of dump '{dump_path}' to database '{db}' in '{host}:{port}'")
        os.environ['PGPASSWORD'] = password

        cmd = "pg_restore --no-password --host {host} --username {username} --dbname {db_name} --port {port} --no-acl --no-owner {dump_filename}".format(
            host=host,
            username=username,
            db_name=db,
            port=port,
            dump_filename=dump_path
        )

        popen = subprocess.Popen(cmd, shell=True)
        popen.wait()

        exit_code = popen.returncode

        if exit_code == 0:
            milestone_message(f"Sucessfully restored schema '{schema}' to database '{db}'!")
        else:
            warning_message(f"pg_restore exited with a non-zero exit code({exit_code}). \n"
                            f"This is *probably* harmless, but please look at the above output and the database before moving on.")

        cur.execute(
            "GRANT USAGE ON SCHEMA {schema_name} TO {user_name};".format(schema_name=schema, user_name=api_user))
        cur.execute(
            "GRANT CREATE ON SCHEMA {schema_name} to {user_name};".format(schema_name=schema, user_name=api_user))

        self.delete_old_backups(cur, schema)

        con.commit()

    @staticmethod
    def __user_to_dump_with(host, port, db, schema, master_user, master_password, *other_credentials):
        owners = _get_owners_in_schema(host, port, db, schema, master_user, master_password)

        if len(owners) > 1:
            fail_with_message("Something is wrong, multiple owners of tables in schema (Owners were {owners}).\n"
                              "Consider unlocking schema first.".format(owners=", ".join(set(owners))))
        elif len(owners) != 1:
            fail_with_message("Could not find owners of tables in schema '{}'.".format(schema))
        else:
            owner = list(owners)[0]

            all_credentials = [(master_user, master_password), *other_credentials]

            for username, password in all_credentials:
                if username in owners:
                    return username, password
            fail_with_message(f"Could not find credentials for owner '{owner}', of tables in schema '{schema}'.")

    def start(self):
        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment

        components_to_migrate = list(filter(lambda x: x in get_all_local_components(), self.args.component))

        if len([x for x in ["pg_dump", "pg_restore"] if which(x) is None]) > 1:
            fail_with_message("The migrate db command requires 'pg_dump' and 'pg_restore'.")

        if self.from_env == self.to_env:
            fail_with_message("Cannot migrate to same environment as you are migrating from.")
        if self.from_env == settings.local_environment:
            fail_with_message("Migrating from local databases are not supported.")

        info_message("Backing up databases of components '{}' in env: '{}' to local folder...".format(
            ", ".join(components_to_migrate),
            self.from_env
        ), bold=True)
        if not self.args.yes:
            if not confirm("Are you sure you want to proceed?", default=False):
                return -1

        self.tmp_dir = tempfile.mkdtemp(prefix="ndla_database_dumps_")
        info_message(f"Using local temporary directory: '{self.tmp_dir}'")

        self.from_db_secrets = _get_db_secrets(components_to_migrate, self.from_env)
        self.dumps_to_restore = []

        with cd(self.tmp_dir) as tmpPath:
            for component in components_to_migrate:
                db_secrets = self.from_db_secrets.get(component)
                with DbTunnel(self.from_env, component, db_secrets) as tunnel:
                    dump_username, dump_password = self.__user_to_dump_with(
                        tunnel.local_bind_address,
                        tunnel.local_bind_port,
                        db_secrets['database'],
                        db_secrets['schema'],
                        db_secrets['master_username'],
                        db_secrets['master_password'],
                        (db_secrets['api_username'], db_secrets['api_password'])
                    )

                    dump_filename = self.dump_db(
                        tunnel.local_bind_address,
                        tunnel.local_bind_port,
                        db_secrets['database'],
                        db_secrets['schema'],
                        dump_username, dump_password
                    )

                    self.dumps_to_restore.append((component, os.path.join(tmpPath.path, dump_filename)))

            self.to_db_secrets = _get_db_secrets(components_to_migrate, self.to_env)

            if not self.args.skip_restore:
                info_message(f"Restoring dumps from temporary directory '{self.tmp_dir}'")
                for component_name, dump_path in self.dumps_to_restore:
                    restore_cmd = RestoreDB(self.args)
                    restore_cmd.to_env = self.to_env
                    restore_cmd.component_name = component_name
                    restore_cmd.dump_path = dump_path
                    restore_cmd.start()

        self.cleanup()

        return 0

    def cleanup(self):
        if self.args.no_cleanup:
            return

        if os.path.exists(self.tmp_dir):
            shutil.rmtree(self.tmp_dir)

    @staticmethod
    def add_args(parser):
        parser.description = MigrateDB.help()
        parser.add_argument("from_environment", help="Environment to dump database from.")
        parser.add_argument("to_environment", help="Environment to restore the database in.")

        parser.add_argument("-c",
                            "--component",
                            help="Name of component to migrate database for. Can be specified multiple times.",
                            action="append")
        parser.add_argument("--yes",
                            "-y",
                            action="store_true",
                            help="Skip interactive checks to make sure you know what you are doing.\n"
                                 "It is recommended that Christian does not use this :)")
        parser.add_argument("--no-cleanup",
                            "-n",
                            action="store_true",
                            help="Skip cleaning up the temporary files after dumping database.\n"
                                 "Useful in cases where you want to use the database dumps somewhere else.")
        parser.add_argument("--skip-restore",
                            "-s",
                            action="store_true",
                            help="Just dump the database to a local temporary directory.\n"
                                 "Useless without --no-cleanup .")
        parser.add_argument("--locked-state",
                            "-l",
                            action="store_true",
                            help="Will leave the tables in a locked state after restore."
                                 "If specified schemas will be locked until '$ ndla migrate lock ...' has been ran")

    @staticmethod
    def completion():
        return (
            env_folders(),
            env_folders()
        )
