import re
from dataclasses import dataclass
from dacite import from_dict

from typing import Any, Tuple, List, Set, cast

import psycopg2

from .. import ndla_settings as settings
from ..Terraform import TerraformOutput
from ..kubectl import Secrets as K8sSecrets
from ..ndla_utils import info_message, fail_with_message


@dataclass
class DBSecret:
    schema: str
    database: str
    host: str
    port: str
    master_username: str
    master_password: str
    api_username: str
    api_password: str


def get_db_connection(
    host: str, port: str | int, db: str, username: str, password: str
) -> Tuple[Any, Any]:
    info_message(f"Connecting to {username}@{db} -> {host}:{port}")
    connection = psycopg2.connect(
        host=host, port=port, dbname=db, user=username, password=password
    )
    return connection, connection.cursor()


def get_tables_and_owner_in_schema(cursor: Any, schema: str) -> List[Tuple[str, str]]:
    cursor.execute(
        "select tablename, tableowner from pg_tables where schemaname = %s;", [schema]
    )
    return list(map(lambda x: (x[0], x[1]), cursor.fetchall()))


def get_sequences_in_schema(cursor: Any, schema: str) -> List[str]:
    cursor.execute(
        "select sequencename from pg_sequences where schemaname=%s", [schema]
    )
    fetched = list(map(lambda x: x[0], cursor.fetchall()))
    return fetched


def get_schemas_in_database(
    host: str, port: int | str, db: str, schema: str, username: str, password: str
) -> list[str]:
    if schema != "taxonomy_api":
        return [schema]

    con, cur = get_db_connection(host, port, db, username, password)
    cur.execute("SELECT schema_name from information_schema.schemata;")

    schemas = []
    for s in cur.fetchall():
        value = s[0]
        is_related_schema = value.startswith(schema)
        is_backup_schema = re.search(rf"{schema}(.*)_backup(.*)", value)
        if is_related_schema and not is_backup_schema:
            schemas.append(s[0])
    return schemas


def lock_sequence(db_cursor: Any, schema: str, sequence: str, master_user: str) -> None:
    info_message(f"Locking sequence {schema}.{sequence}")
    sql = "alter sequence {schema_name}.{sequence_name} owner to {owner}".format(
        schema_name=schema, sequence_name=sequence, owner=master_user
    )

    db_cursor.execute(sql)


def unlock_sequence(db_cursor: Any, schema: str, sequence: str, api_user: str) -> None:
    info_message(f"Unlocking sequence {schema}.{sequence}")
    sql = "alter sequence {schema_name}.{sequence_name} owner to {owner}".format(
        schema_name=schema, sequence_name=sequence, owner=api_user
    )

    db_cursor.execute(sql)


def lock_table(
    db_cursor: Any, schema: str, table: str, master_user: str, api_user: str
) -> None:
    info_message(f"Locking {schema}.{table}")
    sql = (
        "alter table {schema_name}.{table_name} owner to {owner};"
        "grant select on {schema_name}.{table_name} to {read_user};"
    ).format(
        schema_name=schema, table_name=table, owner=master_user, read_user=api_user
    )

    db_cursor.execute(sql)


def unlock_table(db_cursor: Any, schema: str, table: str, api_user: str) -> None:
    info_message(f"Unlocking {schema}.{table}")
    sql = "alter table {schema_name}.{table_name} owner to {owner};".format(
        schema_name=schema, table_name=table, owner=api_user
    )

    db_cursor.execute(sql)


def db_schema_lock(
    host: str,
    port: str | int,
    db_name: str,
    db_schema: str,
    db_master_user: str,
    db_master_pass: str,
    api_user: str,
) -> None:
    info_message(f"Locking tables in database {db_name}", bold=True)
    conn, cur = get_db_connection(host, port, db_name, db_master_user, db_master_pass)

    db_schemas = get_schemas_in_database(
        host, port, db_name, db_schema, db_master_user, db_master_pass
    )

    for schema in db_schemas:
        for table, _ in get_tables_and_owner_in_schema(cur, schema):
            lock_table(cur, schema, table, db_master_user, api_user)

        for sequence in get_sequences_in_schema(cur, schema):
            lock_sequence(cur, schema, sequence, db_master_user)

    conn.commit()


def db_schema_unlock(
    host: str,
    port: str | int,
    db_name: str,
    db_schema: str,
    db_master_user: str,
    db_master_pass: str,
    api_user: str,
) -> None:
    info_message(f"Unlocking tables in database {db_name}", bold=True)
    conn, cur = get_db_connection(host, port, db_name, db_master_user, db_master_pass)

    db_schemas = get_schemas_in_database(
        host, port, db_name, db_schema, db_master_user, db_master_pass
    )

    for schema in db_schemas:
        for table, _ in get_tables_and_owner_in_schema(cur, schema):
            unlock_table(cur, schema, table, api_user)

        for sequence in get_sequences_in_schema(cur, schema):
            unlock_sequence(cur, schema, sequence, api_user)

    conn.commit()


def _get_component_db_secrets(environment: str, component: str) -> DBSecret | None:
    master_secrets = cast(
        dict[Any, Any], TerraformOutput(environment).databases().get(component)
    )
    api_secrets = K8sSecrets(environment).get(f"{component}-database").get("data", {})

    try:
        return DBSecret(
            schema=master_secrets["schema"],
            database=master_secrets["database"],
            host=":".join(master_secrets["host"].split(":")[:-1]),
            port=master_secrets["port"],
            master_username=master_secrets["user"],
            master_password=master_secrets["password"],
            api_username=api_secrets["META_USER_NAME"],
            api_password=api_secrets["META_PASSWORD"],
        )
    except (TypeError, KeyError):
        fail_with_message(
            f"Could not find all database secrets for '{component}' in '{environment}'."
        )
        return None


def _get_owners_in_schema(
    host: str, port: str | int, db: str, schema: str, username: str, password: str
) -> Set[str]:
    con, cur = get_db_connection(host, port, db, username, password)
    try:
        _, owners = zip(*get_tables_and_owner_in_schema(cur, schema))
        return set(owners)
    except ValueError:
        return set()


def _get_db_secrets(components: list[str], env: str) -> dict[str, DBSecret]:
    is_k3d_env = env.startswith("k3d-")
    is_local_env = env == settings.local_environment or is_k3d_env
    d: dict[str, DBSecret] = {}
    if is_local_env:
        for c in components:
            d[c] = from_dict(
                DBSecret,
                {
                    "schema": c.replace("-", "_"),
                    "database": "postgres",
                    "host": "localhost",
                    "port": "31020" if is_k3d_env else "5432",
                    "master_username": "postgres",
                    "master_password": "hemmelig",
                    "api_username": "postgres",
                    "api_password": "hemmelig",
                },
            )
    else:
        for c in components:
            secret = _get_component_db_secrets(env, c)
            if secret:
                d[c] = secret
    return d
