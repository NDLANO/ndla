from pathlib import Path

import pytest

from pyshare import ndla_settings as settings
from pyshare.componentinfo import ComponentInfo


def _make_monorepo(
    root: Path,
    *,
    backend_components: tuple[str, ...] = (),
    frontend_components: tuple[str, ...] = (),
) -> None:
    (root / "backend").mkdir(parents=True, exist_ok=True)
    (root / "frontend").mkdir(parents=True, exist_ok=True)
    for component in backend_components:
        (root / "backend" / component).mkdir(parents=True, exist_ok=True)
    for component in frontend_components:
        component_dir = root / "frontend" / component
        component_dir.mkdir(parents=True, exist_ok=True)
        # build_command requires a build.sh for frontend components.
        (component_dir / "build.sh").touch()


def _refresh_monorepo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    """Recompute the cached monorepo root after arranging the filesystem/env."""
    monkeypatch.setattr(settings, "monorepo_root", settings._resolve_monorepo_root())


@pytest.fixture
def ndla_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(settings, "ndla_home_path", str(tmp_path))
    monkeypatch.setattr(settings, "ndla_deploy_path", str(tmp_path / "deploy"))
    monkeypatch.delenv("NDLA_MONOREPO", raising=False)
    return tmp_path


def test_backend_component_resolves_to_monorepo_backend(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = ndla_home / "ndla"
    _make_monorepo(root, backend_components=("article-api",))
    _refresh_monorepo_root(monkeypatch)

    component = ComponentInfo("test", "article-api", None)

    assert component.build_directory == str(root / "backend")
    assert component.build_command(["1.2.3"]) == [
        str(root / "backend" / "build.sh"),
        "article-api",
        "1.2.3",
    ]


def test_frontend_component_resolves_to_monorepo_frontend(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = ndla_home / "ndla"
    _make_monorepo(root, frontend_components=("ndla-frontend",))
    _refresh_monorepo_root(monkeypatch)

    component = ComponentInfo("test", "ndla-frontend", None)

    assert component.build_directory == str(root / "frontend" / "ndla-frontend")
    assert component.build_command(["1.2.3"]) == [
        str(root / "frontend" / "ndla-frontend" / "build.sh"),
        "1.2.3",
    ]


def test_no_monorepo_falls_back_to_per_repo_layout(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    legacy_repo = ndla_home / "ndla-frontend"
    legacy_repo.mkdir()
    (legacy_repo / "build.sh").touch()
    _refresh_monorepo_root(monkeypatch)

    component = ComponentInfo("test", "ndla-frontend", None)

    assert settings.monorepo_root is None
    assert component.build_directory == str(legacy_repo)


def test_legacy_backend_monorepo_layout_still_works(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The backend repo used to be checked out on its own as `backend`.
    (ndla_home / "backend" / "article-api").mkdir(parents=True)
    _refresh_monorepo_root(monkeypatch)

    component = ComponentInfo("test", "article-api", None)

    assert settings.monorepo_root is None
    assert component.build_directory == str(ndla_home / "backend")
    assert component.build_command(["1.2.3"]) == [
        str(ndla_home / "backend" / "build.sh"),
        "article-api",
        "1.2.3",
    ]


def test_directory_without_backend_and_frontend_is_not_a_monorepo(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (ndla_home / "ndla" / "backend" / "article-api").mkdir(parents=True)
    _refresh_monorepo_root(monkeypatch)

    assert settings.monorepo_root is None


def test_env_override_with_absolute_path(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = ndla_home / "elsewhere" / "checkout"
    _make_monorepo(root, backend_components=("article-api",))
    monkeypatch.setenv("NDLA_MONOREPO", str(root))
    _refresh_monorepo_root(monkeypatch)

    component = ComponentInfo("test", "article-api", None)

    assert component.build_directory == str(root / "backend")


def test_env_override_with_relative_name(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = ndla_home / "custom-checkout"
    _make_monorepo(root, backend_components=("article-api",))
    monkeypatch.setenv("NDLA_MONOREPO", "custom-checkout")
    _refresh_monorepo_root(monkeypatch)

    component = ComponentInfo("test", "article-api", None)

    assert component.build_directory == str(root / "backend")


def test_monorepo_is_found_from_ndla_deploy(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = ndla_home / "checkout"
    _make_monorepo(root, backend_components=("article-api",))
    monkeypatch.setattr(settings, "ndla_deploy_path", str(root / "deploy"))
    _refresh_monorepo_root(monkeypatch)

    component = ComponentInfo("test", "article-api", None)

    assert settings.monorepo_root == str(root)
    assert component.build_directory == str(root / "backend")


def test_ndla_deploy_checkout_wins_over_one_named_ndla(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _make_monorepo(ndla_home / "ndla")
    root = ndla_home / "worktree"
    _make_monorepo(root)
    monkeypatch.setattr(settings, "ndla_deploy_path", str(root / "deploy"))
    _refresh_monorepo_root(monkeypatch)

    assert settings.monorepo_root == str(root)


def test_env_override_wins_over_ndla_deploy(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _make_monorepo(ndla_home / "worktree")
    monkeypatch.setattr(
        settings, "ndla_deploy_path", str(ndla_home / "worktree" / "deploy")
    )
    root = ndla_home / "custom-checkout"
    _make_monorepo(root)
    monkeypatch.setenv("NDLA_MONOREPO", str(root))
    _refresh_monorepo_root(monkeypatch)

    assert settings.monorepo_root == str(root)


def test_env_override_pointing_at_non_monorepo_raises(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (ndla_home / "bogus").mkdir()
    monkeypatch.setenv("NDLA_MONOREPO", str(ndla_home / "bogus"))

    with pytest.raises(EnvironmentError):
        settings._resolve_monorepo_root()


def test_frontend_component_bakes_from_monorepo_root(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = ndla_home / "ndla"
    _make_monorepo(root, frontend_components=("ndla-frontend",))
    (root / "docker-bake.hcl").touch()
    _refresh_monorepo_root(monkeypatch)

    component = ComponentInfo("test", "ndla-frontend", None)

    assert component.bake_file == str(root / "docker-bake.hcl")
    assert component.bake_variables("1.2.3") == {"COMPONENT_VERSION": "1.2.3"}
    assert component.bake_command(
        tags=["repo/ndla-frontend:1.2.3", "repo/ndla-frontend:latest"],
        output="type=registry",
        platforms=["linux/amd64", "linux/arm64"],
    ) == [
        "docker",
        "buildx",
        "bake",
        "-f",
        str(root / "docker-bake.hcl"),
        "ndla-frontend",
        "--set",
        "ndla-frontend.tags=repo/ndla-frontend:1.2.3",
        "--set",
        "ndla-frontend.tags=repo/ndla-frontend:latest",
        "--set",
        "*.platform=linux/amd64,linux/arm64",
        "--set",
        "ndla-frontend.output=type=registry",
    ]


def test_backend_component_bakes_the_shared_backend_target(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = ndla_home / "ndla"
    _make_monorepo(root, backend_components=("article-api",))
    (root / "docker-bake.hcl").touch()
    _refresh_monorepo_root(monkeypatch)

    component = ComponentInfo("test", "article-api", None)

    assert component.bake_file == str(root / "docker-bake.hcl")
    assert component.bake_variables("1.2.3") == {
        "COMPONENT_VERSION": "1.2.3",
        "MODULE": "article-api",
    }
    assert component.bake_command(
        tags=["ndla/article-api:SNAPSHOT"], output="type=docker"
    ) == [
        "docker",
        "buildx",
        "bake",
        "-f",
        str(root / "docker-bake.hcl"),
        "backend",
        "--set",
        "backend.tags=ndla/article-api:SNAPSHOT",
        "--set",
        "backend.output=type=docker",
    ]


def test_monorepo_without_bake_file_does_not_bake(
    ndla_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = ndla_home / "ndla"
    _make_monorepo(
        root,
        backend_components=("article-api",),
        frontend_components=("ndla-frontend",),
    )
    _refresh_monorepo_root(monkeypatch)

    assert ComponentInfo("test", "article-api", None).bake_file is None
    assert ComponentInfo("test", "ndla-frontend", None).bake_file is None
