from argparse import Namespace

from pyshare import ndla_settings as settings
from pyshare.main import _resolve_environment_aliases


def test_resolve_environment_expands_k3d_alias() -> None:
    assert settings.resolve_environment("k3d") == "k3d-ndlalocal"


def test_resolve_environment_leaves_unknown_names_unchanged() -> None:
    for env in ["k3d-ndlalocal", "local", "test", "staging", "prod"]:
        assert settings.resolve_environment(env) == env


def test_resolve_environment_aliases_normalizes_all_env_args() -> None:
    args = Namespace(
        environment="k3d",
        from_environment="k3d",
        to_environment="test",
        env="k3d",
        unrelated="k3d",
    )

    _resolve_environment_aliases(args)

    assert args.environment == "k3d-ndlalocal"
    assert args.from_environment == "k3d-ndlalocal"
    assert args.to_environment == "test"
    assert args.env == "k3d-ndlalocal"
    # Only env-bearing attributes are touched.
    assert args.unrelated == "k3d"


def test_resolve_environment_aliases_tolerates_missing_attrs() -> None:
    args = Namespace(component="audio-api")

    _resolve_environment_aliases(args)  # should not raise

    assert args.component == "audio-api"
