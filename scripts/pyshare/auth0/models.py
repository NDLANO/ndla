import json
import os
from dataclasses import dataclass, field
from typing import Any, TypedDict, Callable

import dacite
from ruamel.yaml import YAML

from .internal.roles_models import PermissionResponse


@dataclass
class Auth0Tenant:
    management_audience: str
    base_url: str


Env = str


@dataclass
class Auth0Grant:
    grant_api: str
    scope: list[str] = field(default_factory=list)

    def __repr__(self) -> str:
        return f"Auth0Grant(grant_api={self.grant_api}, scope={self.scope})"

    def __hash__(self) -> int:
        return hash(self.__repr__())


@dataclass
class ClientAddon:
    accountName: str


@dataclass
class Auth0Client:
    name: str
    description: str
    app_type: str
    token_endpoint_auth_method: str
    jwt_lifetime_seconds: int
    jwt_alg: str
    grant_types: list[str]
    allowed_cors_origins: list[str] = field(default_factory=list)
    allowed_logout_urls: dict[Env, list[str]] = field(default_factory=dict)
    allowed_web_origins: dict[Env, list[str]] = field(default_factory=dict)
    grants: dict[Env, list[Auth0Grant]] = field(default_factory=dict)
    callbacks: dict[Env, list[str]] = field(default_factory=dict)
    addons: dict[str, dict[str, str]] = field(default_factory=dict)


@dataclass
class Auth0Role:
    description: str
    permissions: dict[Env, list[str]]
    emails: list[str]
    name: str | None
    api_identifier: str | None

    def permission_responses(self, env: Env) -> list[PermissionResponse]:
        return [
            PermissionResponse(
                permission_name=permission,
                resource_server_identifier=self.api_identifier or "",
            )
            for permission in self.permissions.get(env, [])
        ]


@dataclass
class Auth0PersonalRoles:
    api_identifier: str
    roles: dict[str, Auth0Role]

    def __post_init__(self) -> None:
        for role_name, role in self.roles.items():
            role.name = role_name
            role.api_identifier = self.api_identifier


@dataclass
class ActionDependency:
    name: str
    version: str


@dataclass
class SupportedTrigger:
    id: str
    version: str


SecretDict = TypedDict("SecretDict", {"name": str, "value": str})


def _load_management_secrets(env: Env) -> list[SecretDict]:
    from ..ndla_settings import ndla_deploy_path

    management_file = os.path.join(
        ndla_deploy_path, "scripts/pyshare/auth0/auth0_management_secrets.json"
    )
    with open(management_file) as fp:
        secrets: list[SecretDict] = []
        js = json.load(fp)
        management_secrets = js[env]
        for name, values in management_secrets.items():
            secrets.append({"name": name, "value": values})
        return secrets


def _load_script(script_path: str) -> str:
    from ..ndla_settings import config_path

    path = os.path.join(config_path, script_path)
    return open(path, "r").read()


@dataclass
class Auth0Action:
    name: str
    script_path: str
    runtime: str
    __loaded_script: str = ""
    use_auth0_management_secrets: bool = False
    dependencies: list[ActionDependency] = field(default_factory=list)
    supported_triggers: list[SupportedTrigger] = field(default_factory=list)
    script_override_roles: bool = False

    @property
    def script(self) -> str:
        if self.__loaded_script:
            return self.__loaded_script
        self.__loaded_script = _load_script(self.script_path)
        return _load_script(self.script_path)

    def map_script(self, func: Callable[[str], str]) -> None:
        self.__loaded_script = func(self.script)

    def get_secrets(self, env: Env) -> list[SecretDict]:
        if self.use_auth0_management_secrets:
            return _load_management_secrets(env)
        return []


@dataclass
class Auth0Api:
    name: str
    identifier: str
    token_expiration: int
    token_expiration_browser_flows: int
    scopes: dict[str, str]
    allow_offline_access: bool = False
    skip_consent_for_verifiable_first_party_clients: bool = True
    signing_alg: str = "RS256"
    enforce_policies: bool = True
    # Is used to add permissions in the Access Token
    token_dialect = "access_token_authz"

    def __post_init__(self) -> None:
        self.scope_list = [
            {"value": key, "description": value} for key, value in self.scopes.items()
        ]


@dataclass
class Auth0Config:
    tenants: dict[str, Auth0Tenant]
    clients: dict[str, Auth0Client]
    available_environments: list[Env]
    personal_roles: Auth0PersonalRoles
    actions: list[Auth0Action]
    api: Auth0Api


def auth0_config_from_dict(d: dict[Any, Any]) -> Auth0Config:
    DaciteConfig = dacite.Config(strict=True)
    return dacite.from_dict(Auth0Config, d, config=DaciteConfig)


def auth0_config_from_config_file() -> Auth0Config:
    from ..ndla_settings import auth0_config_file

    yaml = YAML(typ="safe")
    with open(auth0_config_file, "r") as file:
        config = yaml.load(file)
        return auth0_config_from_dict(config)
