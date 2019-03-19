from .MigrateCommand import MigrateCommand
from ..ndla_utils import get_all_local_components, milestone_message, warning_message, info_message, confirm, \
    fail_with_message
from ..ssh_utils import PortForward, NDLASSHTunnel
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


def get_db_connection(host, port, db, username, password):
    info_message(f"Connecting to {username}@{db} -> {host}:{port}")
    connection = psycopg2.connect(host=host, port=port, dbname=db, user=username, password=password)
    return connection, connection.cursor()


def get_tables_with_owner_in_schema(cursor, schema):
    cursor.execute("select tablename, tableowner from pg_tables where schemaname = %s;", [schema])
    return list(map(lambda x: (x[0], x[1]), cursor.fetchall()))


def execute_db_action_with_open_tunnel(environment, component, db_secrets, action):
    def k8s_action_with_tunnel():
        if environment == settings.local_environment:
            return action("localhost",
                          db_secrets["port"],
                          db_secrets['database'],
                          db_secrets['schema'],
                          db_secrets['master_username'],
                          db_secrets['master_password'],
                          db_secrets['api_username'],
                          db_secrets['api_password'])

        with PortForward(environment, db_secrets['host'], db_secrets['port']) as tunnel:
            return action(tunnel.local_bind_address,
                          tunnel.local_bind_port,
                          db_secrets['database'],
                          db_secrets['schema'],
                          db_secrets['master_username'],
                          db_secrets['master_password'],
                          db_secrets['api_username'],
                          db_secrets['api_password'])

    def ec2_action_with_tunnel():
        if environment == settings.local_environment:
            return action("localhost",
                          db_secrets["port"],
                          db_secrets['database'],
                          db_secrets['schema'],
                          db_secrets['master_username'],
                          db_secrets['master_password'],
                          db_secrets['api_username'],
                          db_secrets['api_password'])

        with NDLASSHTunnel(environment, component, db_secrets['host'], int(db_secrets['port'])) as tunnel:
            return action(tunnel.local_bind_address,
                          tunnel.local_bind_port,
                          db_secrets['database'],
                          db_secrets['schema'],
                          db_secrets['master_username'],
                          db_secrets['master_password'],
                          db_secrets['api_username'],
                          db_secrets['api_password'])

    if settings.env_is_k8s_enabled(environment):
        return k8s_action_with_tunnel()
    else:
        return ec2_action_with_tunnel()


def _get_component_db_secrets(environment, component):
    def k8s_secrets():
        master_secrets = TerraformOutput(environment).databases().get(component)
        api_secrets = K8sSecrets(environment).get(f"{component}-database").get('data')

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


class MigrateDB(MigrateCommand):
    from_env = None
    to_env = None
    tmpDir = None
    from_db_secrets = {}
    to_db_secrets = {}
    dumps_to_restore = []

    def dump_db(self, host, port, db, schema, master_user, master_password, api_user, api_password):
        milestone_message(f"Starting dump of {schema}@{db} - {host}:{port}")

        username, password = self.__user_to_use(host, port, db, schema, master_user, master_password,
                                                [(master_user, master_password), (api_user, api_password)])

        os.environ["PGPASSWORD"] = password
        filename = '{}-{}.dump'.format(db, int(time.time()))
        print("\rBacking up {db} to {fn}\r".format(db=db, fn=filename))
        with open(filename, 'wb') as f:
            cmd = 'pg_dump -Fc -h localhost -U {username} -n {schema} {database} -p {port}' \
                .format(username=username, schema=schema, port=port, database=db)

            popen = subprocess.Popen(cmd, stdout=f, stderr=subprocess.PIPE, shell=True)
            popen.wait()
            f.flush()
        return filename

    @staticmethod
    def __user_to_use(host, port, db, schema, master_user, master_password, credentials):
        con, cur = get_db_connection(host, port, db, master_user, master_password)

        _, owners = zip(*get_tables_with_owner_in_schema(cur, schema))
        owners = set(owners)

        if len(owners) > 1:
            fail_with_message("Something is wrong, multiple owners of tables in schema (Owners were {owners}).\n"
                              "Consider unlocking schema first.".format(owners=", ".join(set(owners))))
        elif len(owners) != 1:
            fail_with_message("Could not find owners of tables in schema '{}'.".format(schema))
        else:
            owner = list(owners)[0]

            for username, password in credentials:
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
                    'database': "postgres",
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
        # TODO: Check if pg_dump and pg_restore exists in PATH somewhere and somehow.
        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment

        components_to_migrate = list(filter(lambda x: x in get_all_local_components(), self.args.component))

        if not self.args.yes:
            if not confirm("Are you sure you want to proceed?", default=False):
                return -1

        if self.from_env == self.to_env:
            fail_with_message("Cannot migrate to same environment as you are migrating from.")
        if self.from_env == settings.local_environment:
            fail_with_message("Migrating from local databases are not supported.")

        self.tmpDir = tempfile.TemporaryDirectory(prefix="ndla_database_dumps_")
        info_message(f"Backing up databases to temporary directory '{self.tmpDir.name}'")

        self.from_db_secrets = self.__get_db_secrets(components_to_migrate, self.from_env)
        self.to_db_secrets = self.__get_db_secrets(components_to_migrate, self.to_env)
        self.dumps_to_restore = []

        with cd(self.tmpDir.name) as tmpPath:
            for component in self.args.component:
                dump_filename = execute_db_action_with_open_tunnel(self.from_env,
                                                                   component, self.from_db_secrets.get(component),
                                                                   self.dump_db)
                self.dumps_to_restore.append(os.path.join(tmpPath.path, dump_filename))

        import pdb;
        pdb.set_trace()

        if not self.args.no_cleanup:
            self.tmpDir.cleanup()
        return 0

    @staticmethod
    def add_args(parser):
        parser.add_argument("from_environment", help="Environment to dump database from.")
        parser.add_argument("to_environment", help="Environment to restore the database in.")
        parser.add_argument("-c", "--component",
                            help="Name of component to migrate database for. Can be specified multiple times.",
                            action="append")
        parser.add_argument("--yes", "-y", action="store_true",
                            help="Skip interactive check to make sure you know what you are doing.")
        parser.add_argument("--no-cleanup", "-n", action="store_true",
                            help="Skip cleaning up the temporary files after dumping database.\n"
                                 "Useful in cases where you want to use the database dumps somewhere else.")
        # TODO: Do we need argument to not restore?

    @staticmethod
    def completion():
        return (
            [],  # Auto-completing environment is difficult
            []
        )
