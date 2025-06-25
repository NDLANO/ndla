from dataclasses import dataclass
from typing import Any

import dacite
from ruamel.yaml import YAML


@dataclass
class Auth0Tenant:
    management_audience: str
    base_url: str


Env = str


@dataclass
class Auth0Config:
    tenants: dict[str, Auth0Tenant]


def auth0_config_from_dict(d: dict[Any, Any]) -> Auth0Config:
    DaciteConfig = dacite.Config(strict=True)
    return dacite.from_dict(Auth0Config, d, config=DaciteConfig)


def auth0_config_from_config_file() -> Auth0Config:
    from ..ndla_settings import auth0_config_file

    yaml = YAML(typ="safe")
    with open(auth0_config_file, "r") as file:
        config = yaml.load(file)
        return auth0_config_from_dict(config)
