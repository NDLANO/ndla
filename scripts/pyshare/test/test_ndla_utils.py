from pyshare import ndla_utils


def test_get_available_environments():
    assert ndla_utils.get_available_environments() == "local prod staging test"
