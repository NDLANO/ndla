from .MigrateCommand import MigrateCommand
from ..ndla_utils import get_all_local_components, milestone_message, warning_message, info_message, confirm, \
    fail_with_message
from ..ssh_utils import DbTunnel
from ..ndla_utils import cd
from .. import ndla_settings as settings
from ..kubectl import Secrets as K8sSecrets
from ..s3 import S3
from ..Terraform import TerraformOutput
import psycopg2
import os
import subprocess
import time
import tempfile
from ..ndla_boto3 import AWSClient
from shutil import which


def get_db_connection(host, port, db, username, password):
    info_message(f"Connecting to {username}@{db} -> {host}:{port}")
    connection = psycopg2.connect(host=host, port=port, dbname=db, user=username, password=password)
    return connection, connection.cursor()


def get_tables_and_owner_in_schema(cursor, schema):
    cursor.execute("select tablename, tableowner from pg_tables where schemaname = %s;", [schema])
    return list(map(lambda x: (x[0], x[1]), cursor.fetchall()))


def lock_table(db_cursor, schema, table, master_user, api_user):
    info_message(f"Locking {schema}.{table}")
    sql = ("alter table {schema_name}.{table_name} owner to {owner};"
           "grant select on {schema_name}.{table_name} to {read_user};").format(
        schema_name=schema,
        table_name=table,
        owner=master_user,
        read_user=api_user)

    db_cursor.execute(sql)


def unlock_table(db_cursor, schema, table, api_user):
    info_message(f"Unlocking {schema}.{table}")
    sql = "alter table {schema_name}.{table_name} owner to {owner};".format(
        schema_name=schema,
        table_name=table,
        owner=api_user)

    db_cursor.execute(sql)


def db_schema_lock(host, port, db_name, db_schema, db_master_user, db_master_pass, api_user):
    info_message(f"Locking tables in schema '{db_schema}'", bold=True)
    conn, cur = get_db_connection(host, port, db_name, db_master_user, db_master_pass)

    for table, _ in get_tables_and_owner_in_schema(cur, db_schema):
        lock_table(cur, db_schema, table, db_master_user, api_user)
    conn.commit()


def db_schema_unlock(host, port, db_name, db_schema, db_master_user, db_master_pass, api_user):
    info_message(f"Unlocking tables in schema '{db_schema}'", bold=True)
    conn, cur = get_db_connection(host, port, db_name, db_master_user, db_master_pass)

    for table, _ in get_tables_and_owner_in_schema(cur, db_schema):
        unlock_table(cur, db_schema, table, api_user)
    conn.commit()


def _get_component_db_secrets(environment, component):
    def k8s_secrets():
        master_secrets = TerraformOutput(environment).databases().get(component)
        api_secrets = K8sSecrets(environment).get(f"{component}-database").get('data')

        try:
            return {
                'schema': master_secrets['schema'],
                'database': master_secrets['database'],
                'host': ":".join(master_secrets['host'].split(':')[:-1]),
                'port': master_secrets['port'],
                'master_username': master_secrets['user'],
                'master_password': master_secrets['password'],
                'api_username': api_secrets['META_USER_NAME'],
                'api_password': api_secrets['META_PASSWORD']
            }
        except (TypeError, KeyError):
            fail_with_message(f"Could not find all database secrets for '{component}' in '{environment}'.")

    def ec2_secrets():
        master_secrets = TerraformOutput(environment).databases().get(f"{component}-postgres")
        api_secrets = S3("{}.secrets.ndla".format(environment), environment).download_as_json(f"{component}.secrets")

        try:
            return {
                'schema': master_secrets['schema'],
                'database': master_secrets['database'],
                'host': master_secrets['host'],
                'port': master_secrets['port'],
                'master_username': master_secrets['user'],
                'master_password': master_secrets['password'],
                'api_username': api_secrets['META_USER_NAME'],
                'api_password': api_secrets['META_PASSWORD']
            }
        except (TypeError, KeyError):
            fail_with_message(f"Could not find all database secrets for '{component}' in '{environment}'.")

    if settings.env_is_k8s_enabled(environment):
        return k8s_secrets()
    else:
        return ec2_secrets()


def _get_owners_in_schema(host, port, db, schema, username, password):
    con, cur = get_db_connection(host, port, db, username, password)
    try:
        _, owners = zip(*get_tables_and_owner_in_schema(cur, schema))
        owners = set(owners)
    except ValueError:
        owners = set()

    return owners


class MigrateDB(MigrateCommand):
    @staticmethod
    def help():
        return "Dumps database to local, connects and restores dumped databases to new env"

    from_env = None
    to_env = None
    k8s_envs = None
    tmpDir = None
    from_db_secrets = {}
    to_db_secrets = {}
    dumps_to_restore = []

    def dump_db(self, host, port, db, schema, username, password):
        milestone_message(f"Starting dump of {schema}@{db} - {host}:{port}")

        os.environ["PGPASSWORD"] = password
        filename = '{}-{}.dump'.format(db, int(time.time()))
        info_message("\rBacking up {db} to {fn}\r".format(db=db, fn=filename))
        with open(filename, 'wb') as f:
            cmd = 'pg_dump -Fc -h localhost -U {username} -n {schema} {database} -p {port}' \
                .format(username=username, schema=schema, port=port, database=db)

            popen = subprocess.Popen(cmd, stdout=f, stderr=subprocess.PIPE, shell=True)
            popen.wait()
            f.flush()
        return filename

    def restore_db(self, host, port, db, schema, username, password, dump_path, api_user):
        con, cur = get_db_connection(host, port, db, username, password)

        cur.execute("SELECT schema_name from information_schema.schemata where schema_name = '{}';".format(schema))
        schema_with_schemaname = cur.fetchall()

        if len(schema_with_schemaname) != 0:
            warning_message(f"Found {schema} in database '{db}' already.")
            if not self.args.yes:
                if not confirm("Would like to rename existing schema and proceed with restore?", default=False):
                    fail_with_message("Quitting...")

            new_schema_name = f"{schema}_backup_{int(time.time())}"
            info_message(f"Renaming old schema '{schema}' to '{new_schema_name}")
            cur.execute("ALTER SCHEMA {old_schema_name} "
                        "RENAME TO {new_schema_name};".format(old_schema_name=schema, new_schema_name=new_schema_name))
            con.commit()

        milestone_message(f"Starting restore of dump '{dump_path}' to database '{db}' in '{host}:{port}'")
        os.environ['PGPASSWORD'] = password

        cmd = "pg_restore --no-password --host {host} " \
              "--username {username} --dbname {db_name} --port {port} --no-acl --no-owner {dump_filename}".format(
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

    @staticmethod
    def __get_db_secrets(components, env):
        d = {}
        if env == settings.local_environment:
            for c in components:
                d[c] = {
                    'schema': c.replace('-', '_'),
                    'database': 'postgres',
                    'host': 'localhost',
                    'port': '5432',
                    'master_username': 'postgres',
                    'master_password': 'hemmelig',
                    'api_username': 'postgres',
                    'api_password': 'hemmelig'
                }
        else:
            for c in components:
                d[c] = _get_component_db_secrets(env, c)
        return d

    def start(self):
        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment
        self.k8s_envs = settings.k8s_environments.copy()

        from_k8s = self.from_env in settings.k8s_environments and not self.args.force_from_ec2
        to_k8s = self.to_env in settings.k8s_environments

        if self.args.force_from_ec2:
            settings.k8s_environments = list(filter(lambda x: self.from_env != x, settings.k8s_environments))

        components_to_migrate = list(filter(lambda x: x in get_all_local_components(), self.args.component))

        if len([x for x in ["pg_dump", "pg_restore"] if which(x) is None]) > 1:
            fail_with_message("The migrate db command requires 'pg_dump' and 'pg_restore'.")

        if self.from_env == self.to_env:
            if from_k8s == to_k8s:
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

        self.tmpDir = tempfile.TemporaryDirectory(prefix="ndla_database_dumps_")
        info_message(f"Using local temporary directory: '{self.tmpDir.name}'")

        self.from_db_secrets = self.__get_db_secrets(components_to_migrate, self.from_env)
        self.dumps_to_restore = []

        with cd(self.tmpDir.name) as tmpPath:
            for component in components_to_migrate:
                db_secrets = self.from_db_secrets.get(component)
                with DbTunnel(self.from_env, component, db_secrets) as tunnel:
                    dump_username, dump_password = self.__user_to_dump_with(tunnel.local_bind_address,
                                                                            tunnel.local_bind_port,
                                                                            db_secrets['database'],
                                                                            db_secrets['schema'],
                                                                            db_secrets['master_username'],
                                                                            db_secrets['master_password'],
                                                                            (db_secrets['api_username'],
                                                                             db_secrets['api_password']))

                    dump_filename = self.dump_db(tunnel.local_bind_address,
                                                 tunnel.local_bind_port,
                                                 db_secrets['database'],
                                                 db_secrets['schema'],
                                                 dump_username, dump_password)

                    self.dumps_to_restore.append((component, os.path.join(tmpPath.path, dump_filename)))

            settings.k8s_environments = self.k8s_envs.copy()
            self.to_db_secrets = self.__get_db_secrets(components_to_migrate, self.to_env)

            if not self.args.skip_restore:
                info_message(f"Restoring dumps from temporary directory '{self.tmpDir.name}'")
                for component_name, dump_path in self.dumps_to_restore:
                    db_secrets = self.to_db_secrets.get(component_name)
                    with DbTunnel(self.to_env, component_name, db_secrets) as tunnel:
                        self.restore_db(tunnel.local_bind_address,
                                        tunnel.local_bind_port,
                                        db_secrets['database'],
                                        db_secrets['schema'],
                                        db_secrets['master_username'],
                                        db_secrets['master_password'],
                                        dump_path,
                                        db_secrets['api_username'])

                        if self.args.locked_state:
                            db_schema_lock(tunnel.local_bind_address,
                                           tunnel.local_bind_port,
                                           db_secrets['database'],
                                           db_secrets['schema'],
                                           db_secrets['master_username'],
                                           db_secrets['master_password'],
                                           db_secrets['api_username'])
                        else:

                            db_schema_unlock(tunnel.local_bind_address,
                                             tunnel.local_bind_port,
                                             db_secrets['database'],
                                             db_secrets['schema'],
                                             db_secrets['master_username'],
                                             db_secrets['master_password'],
                                             db_secrets['api_username'])

        if not self.args.no_cleanup:
            self.tmpDir.cleanup()
        return 0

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
        parser.add_argument("--force-from-ec2",
                            "-e",
                            action="store_true",
                            help="Forces from-environment to be ec2 even if environment is specified in settings as kubernetes environment.")

    @staticmethod
    def completion():
        return (
            [],  # Auto-completing environment is difficult
            []
        )
