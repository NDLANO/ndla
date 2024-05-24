import os
from pyshare import ndla_settings as settings
from ..Roles import Roles, RoleDetail


def test_read_roles_from_spec():
    role = Roles("test", "")
    roles_test = role.read_roles_from_spec(
        os.path.join(
            settings.ndla_deploy_path,
            "scripts/pyshare/auth0/test/auth0-config-testfile.yml",
        ),
        "test",
    )
    roles_prod = role.read_roles_from_spec(
        os.path.join(
            settings.ndla_deploy_path,
            "scripts/pyshare/auth0/test/auth0-config-testfile.yml",
        ),
        "prod",
    )

    assert len(roles_test) == 2
    assert len(roles_test[0].permissions) == 2
    assert len(roles_test[0].emails) == 2
    assert len(roles_test[1].permissions) == 1
    assert len(roles_test[1].emails) == 3

    assert len(roles_prod) == 1
    assert len(roles_prod[0].permissions) == 3
    assert len(roles_prod[0].emails) == 2
