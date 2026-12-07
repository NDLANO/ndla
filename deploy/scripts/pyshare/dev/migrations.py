import re
from pathlib import Path

MIGRATION_FILE = re.compile(r"^V(\d+(?:[._]\d+)*)__.+\.(sql|scala|java)$")
HISTORY_TABLES = ("schema_version", "flyway_schema_history")


def _normalize(version: str) -> str:
    return ".".join(str(int(part)) for part in re.split(r"[._]", version))


def _sort_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def local_migration_versions(source_root: Path, component: str) -> set[str]:
    main = source_root / "backend" / component / "src" / "main"
    versions: set[str] = set()
    for path in main.rglob("V*__*"):
        if "db/migration" not in path.parent.as_posix():
            continue
        match = MIGRATION_FILE.match(path.name)
        if match:
            versions.add(_normalize(match.group(1)))
    return versions


def pending_migrations(local: set[str], applied: set[str]) -> list[str]:
    return sorted(local - {_normalize(v) for v in applied}, key=_sort_key)


def applied_versions(
    host: str, port: int, database: str, user: str, password: str, schema: str
) -> set[str] | None:
    """Versions Flyway has applied, or None if the schema has no migration history table."""
    import psycopg2

    with (
        psycopg2.connect(
            host=host,
            port=port,
            dbname=database,
            user=user,
            password=password,
            connect_timeout=10,
        ) as connection,
        connection.cursor() as cursor,
    ):
        for table in HISTORY_TABLES:
            cursor.execute("SELECT to_regclass(%s)", (f"{schema}.{table}",))
            row = cursor.fetchone()
            if not row or row[0] is None:
                continue
            cursor.execute(
                f'SELECT version FROM "{schema}"."{table}" '
                "WHERE success AND version IS NOT NULL"
            )
            return {str(version) for (version,) in cursor.fetchall()}
    return None


def find_source_root(start: Path, component: str) -> Path | None:
    for directory in [start, *start.parents]:
        if (directory / "backend" / component / "src").is_dir():
            return directory
    return None
