from .MigrateCommand import MigrateCommand
from .db import get_db_connection, get_tables_with_owner_in_schema, _get_component_db_secrets, execute_db_action_with_open_tunnel
from .. import ndla_settings as settings
from ..ndla_utils import get_all_local_components, warning_message, info_message, confirm, \
    fail_with_message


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


def db_schema_lock(host, port, db_name, db_schema, db_master_user, db_master_pass, api_user, api_password):
    info_message(f"Locking tables in schema '{db_schema}'", bold=True)
    conn, cur = get_db_connection(host, port, db_name, db_master_user, db_master_pass)

    for table, _ in get_tables_with_owner_in_schema(cur, db_schema):
        lock_table(cur, db_schema, table, db_master_user, api_user)
    conn.commit()


def db_schema_unlock(host, port, db_name, db_schema, db_master_user, db_master_pass, api_user, api_password):
    info_message(f"Unlocking tables in schema '{db_schema}'", bold=True)
    conn, cur = get_db_connection(host, port, db_name, db_master_user, db_master_pass)

    for table, _ in get_tables_with_owner_in_schema(cur, db_schema):
        unlock_table(cur, db_schema, table, api_user)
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

        if self.args.yes or confirm("Are you sure you want to proceed?", default=False):
            if will_lock:
                for component_to_lock_for in components_to_lock:
                    execute_db_action_with_open_tunnel(self.env, component_to_lock_for,
                                                       self.db_secrets.get(component_to_lock_for), db_schema_lock)

                # Wait for a keypress if unlocking as well
                if will_unlock:
                    input("Waiting for keypress to unlock...")

            if will_unlock:
                for component_to_unlock_for in components_to_lock:
                    execute_db_action_with_open_tunnel(self.env, component_to_unlock_for,
                                                       self.db_secrets.get(component_to_unlock_for), db_schema_unlock)

        return 0

    def __get_db_secrets(self, components):
        d = {}
        for c in components:
            d[c] = _get_component_db_secrets(self.env, c)
        return d

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="Environment to lock the database in.")
        parser.add_argument("-c", "--component",
                            help="Name of component to lock database for. Can be specified multiple times.",
                            action="append")
        parser.add_argument('--yes', '-y', action="store_true",
                            help="Skip interactive check to make sure you know what you are doing.")

        group = parser.add_mutually_exclusive_group(required=False)
        group.add_argument('--only-lock', '-l', action="store_true",
                           help="Used to just lock databases and exit, rather than wait for keypress to unlock.")
        group.add_argument('--only-unlock', '-u', action="store_true",
                           help="Used to just unlock databases locked with --only-lock, or after a failed unlock.")

    @staticmethod
    def completion():
        return (
            [],  # Auto-completing environment is difficult
        )
