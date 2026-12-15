import pytest

from pyshare import ndla_settings as settings
from pyshare.componentinfo import ComponentInfo
from pyshare.deploy_helpers.images import build_target_image_for_component


def test_build_target_image_for_component_k3d_snapshot_uses_local_image() -> None:
    component_info = ComponentInfo("k3d-ndlalocal", "audio-api", settings.snapshot_tag)
    current_image = (
        "123456789012.dkr.ecr.eu-central-1.amazonaws.com/ndla/audio-api:1.2.3"
    )

    assert (
        build_target_image_for_component(current_image, component_info)
        == "ndla/audio-api:SNAPSHOT"
    )


def test_build_target_image_for_component_k3d_release_uses_ecr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setitem(settings.aws_accounts, "prod", "999999999999")
    component_info = ComponentInfo("k3d-ndlalocal", "audio-api", "deadbeef")
    current_image = "docker.io/ndla/audio-api:old"

    assert (
        build_target_image_for_component(current_image, component_info)
        == "999999999999.dkr.ecr.eu-central-1.amazonaws.com/ndla/audio-api:deadbeef"
    )


def test_build_target_image_for_component_non_k3d_uses_current_registry() -> None:
    component_info = ComponentInfo("dev", "audio-api", "deadbeef")
    current_image = "docker.io/ndla/audio-api:old"

    assert (
        build_target_image_for_component(current_image, component_info)
        == "docker.io/ndla/audio-api:deadbeef"
    )
