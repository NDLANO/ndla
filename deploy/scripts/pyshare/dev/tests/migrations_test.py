from pathlib import Path

from pyshare.dev.migrations import (
    find_source_root,
    local_migration_versions,
    pending_migrations,
)


def _touch(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("")


def test_local_versions_come_from_sql_and_code_migrations(tmp_path: Path) -> None:
    main = tmp_path / "backend" / "draft-api" / "src" / "main"
    _touch(main / "resources/no/ndla/draftapi/db/migration/V1__Create_tables.sql")
    _touch(main / "resources/no/ndla/draftapi/db/migration/V2_1__Add_column.sql")
    _touch(main / "scala/no/ndla/draftapi/db/migration/V3__ConvertThings.scala")
    _touch(main / "scala/no/ndla/draftapi/service/V9__NotAMigration.scala")
    _touch(main / "resources/no/ndla/draftapi/db/migration/R__Repeatable.sql")

    assert local_migration_versions(tmp_path, "draft-api") == {"1", "2.1", "3"}


def test_pending_migrations_compare_normalized_versions() -> None:
    assert pending_migrations({"1", "2.1", "10", "11"}, {"1", "2_1", "10"}) == ["11"]
    assert pending_migrations({"1", "2"}, {"1", "2", "3"}) == []
    assert pending_migrations({"1", "2"}, set()) == ["1", "2"]


def test_only_versions_newer_than_the_newest_applied_are_pending() -> None:
    # Flyway skips older unapplied versions, e.g. article-api's disabled V61 placeholder.
    assert pending_migrations({"60", "61", "62", "71", "72"}, {"60", "62", "71"}) == [
        "72"
    ]


def test_source_root_is_found_from_a_subdirectory(tmp_path: Path) -> None:
    (tmp_path / "backend" / "draft-api" / "src").mkdir(parents=True)
    nested = tmp_path / "frontend" / "ndla-frontend"
    nested.mkdir(parents=True)

    assert find_source_root(nested, "draft-api") == tmp_path
    assert find_source_root(nested, "image-api") is None
