import argparse
from unittest.mock import Mock

import pytest

from pyshare import deploy
from pyshare.componentinfo import ComponentInfo
from pyshare.deploy_helpers import deploy_hooks
from pyshare.deploy_helpers.notifications import DeploymentInfo


def test_run_post_deploy_hooks_invokes_registered_hooks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    called: list[tuple[str, DeploymentInfo]] = []

    def hook(component_info: ComponentInfo, deploy_info: DeploymentInfo) -> None:
        called.append((component_info.component_name, deploy_info))

    component_info = ComponentInfo("dev", "ndla-frontend", "123")
    deploy_info = DeploymentInfo("ndla-frontend", "old", "new")
    monkeypatch.setattr(deploy_hooks, "_post_deploy_hooks", {"ndla-frontend": [hook]})
    monkeypatch.setattr(deploy_hooks, "_global_post_deploy_hooks", [])

    deploy_hooks.run_post_deploy_hooks(component_info, deploy_info)

    assert called == [("ndla-frontend", deploy_info)]


def test_run_post_deploy_hooks_logs_and_continues_on_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    errors: list[str] = []
    ran: list[str] = []

    def failing_hook(
        _component_info: ComponentInfo, _deploy_info: DeploymentInfo
    ) -> None:
        raise RuntimeError("boom")

    def succeeding_hook(
        _component_info: ComponentInfo, _deploy_info: DeploymentInfo
    ) -> None:
        ran.append("ok")

    component_info = ComponentInfo("dev", "ndla-frontend", "123")
    deploy_info = DeploymentInfo("ndla-frontend", "old", "new")
    monkeypatch.setattr(
        deploy_hooks,
        "_post_deploy_hooks",
        {"ndla-frontend": [failing_hook, succeeding_hook]},
    )
    monkeypatch.setattr(deploy_hooks, "_global_post_deploy_hooks", [])
    monkeypatch.setattr(
        deploy_hooks, "error_message", lambda message: errors.append(str(message))
    )

    deploy_hooks.run_post_deploy_hooks(component_info, deploy_info)

    assert ran == ["ok"]
    assert len(errors) == 1
    assert "Post-deploy hook" in errors[0]


def test_deploy_triggers_post_deploy_hooks(monkeypatch: pytest.MonkeyPatch) -> None:
    component_info = ComponentInfo("dev", "ndla-frontend", "123")
    deploy_info = DeploymentInfo(component_info.component_name, "old", "new")

    monkeypatch.setattr(deploy, "environment_is_correctly_set_up", lambda: True)
    monkeypatch.setattr(deploy, "_validate_branch", lambda _ci: None)

    run_post_hook = Mock()
    monkeypatch.setattr(deploy, "run_post_deploy_hooks", run_post_hook)

    deploy_cmd = deploy.Deploy(argparse.Namespace())
    deploy_cmd.kubectl = Mock()
    monkeypatch.setattr(
        deploy_cmd, "_update_deployment_image", Mock(return_value=deploy_info)
    )
    monkeypatch.setattr(deploy_cmd, "_deploy_companions", Mock())

    deploy_cmd._deploy_to_server(component_info, "5m0s")

    run_post_hook.assert_called_once_with(component_info, deploy_info)
