from .MigrateCommand import MigrateCommand
from ..ndla_utils import get_all_local_components, milestone_message, warning_message, info_message, confirm, \
    fail_with_message
from ..ssh_utils import PortForward, NDLASSHTunnel
from .. import ndla_settings as settings
from ..kubectl import Secrets as K8sSecrets
from ..s3 import S3
from ..Terraform import TerraformOutput
import psycopg2


def get_db_connection(host, port, db, username, password):
    info_message(f"Connecting to {username}@{db} -> {host}:{port}")
    connection = psycopg2.connect(host=host, port=port, dbname=db, user=username, password=password)
    return connection, connection.cursor()


def get_tables_in_schema(cursor, schema):
    cursor.execute("select tablename from pg_tables where schemaname = %s;", [schema])
    return list(map(lambda x: x[0], cursor.fetchall()))


def lock_table(db_cursor, schema, table, master_user, api_user):
    info_message(f"Locking {schema}.{table}")
    sql = ("alter table {schema_name}.{table_name} owner to {owner};"
           "grant select on {schema_name}.{table_name} to {read_user};").format(
        schema_name=schema,
        table_name=table,
        owner=master_user,
        read_user=api_user)

    db_cursor.execute(sql)


def unlock_table(db_cursor, schema, table, master_user, api_user):
    info_message(f"Unlocking {schema}.{table}")
    sql = "alter table {schema_name}.{table_name} owner to {owner};".format(
        schema_name=schema,
        table_name=table,
        owner=api_user)

    db_cursor.execute(sql)


def db_schema_lock(host, port, db_name, db_schema, db_master_user, db_master_pass, api_user):
    conn, cur = get_db_connection(host, port, db_name, db_master_user, db_master_pass)

    for table in get_tables_in_schema(cur, db_schema):
        lock_table(cur, db_schema, table, db_master_user, api_user)
    conn.commit()


def db_schema_unlock(host, port, db_name, db_schema, db_master_user, db_master_pass, api_user):
    conn, cur = get_db_connection(host, port, db_name, db_master_user, db_master_pass)

    for table in get_tables_in_schema(cur, db_schema):
        unlock_table(cur, db_schema, table, db_master_user, api_user)
    conn.commit()


class DbLockCommand(MigrateCommand):
    env = None
    db_secrets = {}

    def start(self):
        self.env = self.args.environment

        if self.env == settings.local_environment:
            fail_with_message("Locking database for local environment is not supported...")

        components_to_lock = list(filter(lambda x: x in get_all_local_components(), self.args.component))

        will_lock = self.args.only_lock or not self.args.only_unlock
        will_unlock = self.args.only_unlock or not self.args.only_lock

        if will_lock:
            warning_message("Locking databases for components in '{}': '{}'.".format(self.args.environment,
                                                                                     "', '".join(components_to_lock)))

        self.db_secrets = self.__get_db_secrets(components_to_lock)

        if confirm("Are you sure you want to proceed?", default=False) or self.args.yes:
            if will_lock:
                for component_to_lock_for in components_to_lock:
                    self.lock_for_component(component_to_lock_for, self.db_secrets.get(component_to_lock_for),
                                            db_schema_lock)

                # Wait for a keypress if unlocking as well
                if will_unlock:
                    input("Waiting for keypress to unlock...")

            if will_unlock:
                for component_to_unlock_for in components_to_lock:
                    self.lock_for_component(component_to_unlock_for, self.db_secrets.get(component_to_unlock_for),
                                            db_schema_unlock)

        return 0

    def __get_db_secrets(self, components):
        d = {}
        for c in components:
            d[c] = self.__get_component_db_secrets(c)
        return d

    def __get_component_db_secrets(self, component):
        def k8s_secrets():
            master_secrets = TerraformOutput(self.env).databases().get(component)
            api_secrets = K8sSecrets(self.env).get(f"{component}-database").get('data')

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
                fail_with_message(f"Could not find all database secrets for '{component}' in '{self.env}'.")

        def ec2_secrets():
            master_secrets = TerraformOutput(self.env).databases().get(f"{component}-postgres")
            api_secrets = S3("{}.secrets.ndla".format(self.env), self.env).download_as_json(f"{component}.secrets")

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
                fail_with_message(f"Could not find all database secrets for '{component}' in '{self.env}'.")

        if settings.env_is_k8s_enabled(self.env):
            return k8s_secrets()
        else:
            return ec2_secrets()

    def lock_for_component(self, component, db_secrets, action):
        def k8s_lock():
            with PortForward(self.env, db_secrets['host'], db_secrets['port'], 9000) as tunnel:
                action(tunnel.local_bind_address,
                       tunnel.local_bind_port,
                       db_secrets['database'],
                       db_secrets['schema'],
                       db_secrets['master_username'],
                       db_secrets['master_password'],
                       db_secrets['api_username'])

        def ec2_lock():
            with NDLASSHTunnel(self.env, component, db_secrets['host'], int(db_secrets['port']), 9000) as tunnel:
                action(tunnel.local_bind_address,
                       tunnel.local_bind_port,
                       db_secrets['database'],
                       db_secrets['schema'],
                       db_secrets['master_username'],
                       db_secrets['master_password'],
                       db_secrets['api_username'])

        if settings.env_is_k8s_enabled(self.env):
            return k8s_lock()
        else:
            return ec2_lock()

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="Environment to lock the database in.")
        parser.add_argument("-c", "--component",
                            help="Name of component to lock database for. Can be specified multiple times.",
                            action="append")

        group = parser.add_mutually_exclusive_group(required=False)
        group.add_argument('--only-lock', '-l', action="store_true",
                           help="Used to just lock databases and exit, rather than wait for keypress to unlock.")
        group.add_argument('--only-unlock', '-u', action="store_true",
                           help="Used to just unlock databases locked with --only-lock, or after a failed unlock.")
        group.add_argument('--yes', '-y', action="store_true",
                           help="Skip interactive check to make sure you know what you are doing.")

    @staticmethod
    def completion():
        return (
            [],  # Auto-completing environment is difficult
        )
