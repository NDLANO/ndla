from dataclasses import dataclass
from typing import Literal
from ruamel.yaml import YAML
from ... import ndla_settings as settings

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

    def items(self):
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
class CerpusConsumer:
    client_id: str
    client_public_key: str
    rate_limit: RateLimitConfig


@dataclass
class KongConsumers:
    rate_limit: dict[str, RateLimitConfig]
    prod: ConsumerEnvConfig
    staging: ConsumerEnvConfig
    test: ConsumerEnvConfig
    ff: CopyConsumer
    local: CopyConsumer
    cerpus: CerpusConsumer  # TODO: Figure out why this exists and maybe remove it?

    def getenv(self, env: str) -> ConsumerEnvConfig:
        match env:
            case "prod":
                return self.prod
            case "staging":
                return self.staging
            case "test":
                return self.test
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

    @staticmethod
    def from_dict(d: dict):
        DaciteConfig = dacite.Config(strict=True)
        return dacite.from_dict(KongConfig, d, config=DaciteConfig)


def kong_config_from_config_file() -> KongConfig:
    yaml = YAML(typ="safe")
    with open(settings.kong_config_file, "r") as file:
        kong_config = yaml.load(file)
        return KongConfig.from_dict(kong_config)
