from dataclasses import dataclass
from typing import Literal, Any
from ruamel.yaml import YAML

import dacite


@dataclass
class UpstreamHost:
    local: str
    test: str
    staging: str
    prod: str

    def get_env(self, env: str) -> str | None:
        match env:
            case "prod":
                return self.prod
            case "staging":
                return self.staging
            case "test":
                return self.test
            case "local":
                return self.local
        return None


@dataclass
class KongService:
    port: int | None
    hostname: str | None
    scheme: str | None
    path: str | None
    upstream_host: str | UpstreamHost | None
    prod_enabled: bool = True


@dataclass
class KongVersion:
    version: str


@dataclass
class KongRouteConfig:
    type: Literal["secured", "open"]
    response_caching: bool | str
    paths: list[str]
    upstream_path: str | None
    strip_path: bool = False
    preserve_host: bool = False


@dataclass
class KongRoute:
    secured: KongRouteConfig | None
    open: KongRouteConfig | None

    def items(self) -> list[tuple[str, KongRouteConfig]]:
        """To be used in a for loop to iterate over the items of the KongRoute"""
        kv = []
        if self.secured:
            kv.append(("secured", self.secured))
        if self.open:
            kv.append(("open", self.open))
        return kv


@dataclass
class RateLimitConfig:
    second: int
    minute: int
    hour: int


@dataclass
class AnonymousAccess:
    consumer_name: str
    rate_limit: RateLimitConfig


@dataclass
class ConsumerClientConfig:
    client_id: str
    rate_limit: str


@dataclass
class ConsumerEnvConfig:
    public_key: str
    clients: dict[str, ConsumerClientConfig]


@dataclass
class CopyConsumer:
    copy_env: str


@dataclass
class KongConsumers:
    rate_limit: dict[str, RateLimitConfig]
    prod: ConsumerEnvConfig
    staging: ConsumerEnvConfig
    test: ConsumerEnvConfig
    ff: CopyConsumer
    local: CopyConsumer

    def getenv(self, env: str) -> ConsumerEnvConfig:
        match env:
            case "prod":
                return self.prod
            case "staging":
                return self.staging
            case "test":
                return self.test
            case "ff":
                return self.getenv(self.ff.copy_env)
            case "local":
                return self.getenv(self.local.copy_env)
        raise Exception(
            f"Tried looking up env '{env}' failed as it is not defined in `Consumers` type."
        )

    def get_public_key_for_env(self, env: str) -> str:
        match env:
            case "prod":
                return self.prod.public_key
            case "staging":
                return self.staging.public_key
            case "test":
                return self.test.public_key
            case _:
                raise Exception(
                    f"Tried looking up public key for env '{env}' failed as it is not defined in `Consumers` type."
                )


@dataclass
class KongConfig:
    services: dict[str, KongService]
    routes: dict[str, KongRoute]
    kong: KongVersion
    anonymous_access: AnonymousAccess
    consumers: KongConsumers


def kongconfig_from_dict(d: dict[Any, Any]) -> KongConfig:
    DaciteConfig = dacite.Config(strict=True)
    return dacite.from_dict(KongConfig, d, config=DaciteConfig)


def kong_config_from_config_file() -> KongConfig:
    from ...ndla_settings import kong_config_file

    yaml = YAML(typ="safe")
    with open(kong_config_file, "r") as file:
        kong_config = yaml.load(file)
        return kongconfig_from_dict(kong_config)
