import psycopg2


class Database(object):
    host = None
    port = None
    db_name = None
    user = None
    password = None

    def __init__(self, host, port, dbname, user, password):
        self.host = host
        self.port = port
        self.db_name = dbname
        self.user = user
        self.password = password

    def __connect(self):
        connection_string = (
            "host='{}' port='{}' dbname='{}' user='{}' password='{}'".format(
                self.host, self.port, self.db_name, self.user, self.password
            )
        )
        conn = psycopg2.connect(connection_string)
        cur = conn.cursor()

        return conn, cur

    def __close_connection(self, curr, con):
        curr.close()
        con.close()

    def create_schema_and_user_if_not_existing(self, user_schema, password):
        conn, cur = self.__connect()
        user_created = False

        if not self.schema_exists(cur, user_schema):
            cur.execute("CREATE SCHEMA {};".format(user_schema))

        if not self.user_exists(cur, user_schema):
            cur.execute(
                "CREATE USER {} with PASSWORD '{}';".format(user_schema, password)
            )
            cur.execute(
                "GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA {} TO {};".format(
                    user_schema, user_schema
                )
            )
            cur.execute(
                "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA {} TO {};".format(
                    user_schema, user_schema
                )
            )
            user_created = True

        cur.execute(
            "GRANT CONNECT ON DATABASE {} to {};".format(self.db_name, user_schema)
        )
        cur.execute(
            "GRANT CREATE ON DATABASE {} to {};".format(self.db_name, user_schema)
        )
        cur.execute("GRANT USAGE ON SCHEMA {} to {};".format(user_schema, user_schema))
        cur.execute("GRANT CREATE ON SCHEMA {} to {};".format(user_schema, user_schema))

        conn.commit()

        self.__close_connection(conn, cur)
        return user_created

    def alter_password(self, user, new_password):
        conn, cur = self.__connect()

        cur.execute("ALTER USER {} WITH PASSWORD '{}';".format(user, new_password))
        conn.commit()

        self.__close_connection(conn, cur)
        return True

    @staticmethod
    def user_exists(cursor, user_name):
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname='{}';".format(user_name))
        user_exists = cursor.fetchone()
        return user_exists is not None

    @staticmethod
    def schema_exists(cursor, schema_name):
        cursor.execute(
            "SELECT 1 FROM information_schema.schemata WHERE schema_name = '{}';".format(
                schema_name
            )
        )
        schema_exists = cursor.fetchone()
        return schema_exists is not None
