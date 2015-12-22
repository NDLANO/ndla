from pyshare import ndla_utils


def test_get_available_environments():
    assert ndla_utils.get_available_environments() == "local prod test"


def test_remote_env_folders():
    assert ndla_utils.remote_env_folders() == ["prod", "test"]
