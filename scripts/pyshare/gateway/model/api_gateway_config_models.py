from dataclasses import dataclass
from typing import Literal

import dacite


@dataclass
class UpstreamHost:
    local: str
    test: str
    staging: str
    prod: str


@dataclass
class Service:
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
class Route:
    @dataclass
    class RouteConfig:
        type: Literal["secured", "open"]
        response_caching: bool | str
        paths: list[str]
        upstream_path: str | None
        strip_path: bool = False
        preserve_host: bool = False

    secured: RouteConfig | None
    open: RouteConfig | None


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
class ConsumerEnvConfig:
    @dataclass
    class ConsumerClientConfig:
        client_id: str
        rate_limit: str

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
class Consumers:
    rate_limit: dict[str, RateLimitConfig]
    prod: ConsumerEnvConfig
    staging: ConsumerEnvConfig
    test: ConsumerEnvConfig
    ff: CopyConsumer
    local: CopyConsumer
    cerpus: CerpusConsumer  # TODO: Figure out why this exists and maybe remove it?


@dataclass
class KongConfig:
    services: dict[str, Service]
    routes: dict[str, Route]
    kong: KongVersion
    anonymous_access: AnonymousAccess
    consumers: Consumers

    @staticmethod
    def from_dict(d: dict) -> Service:
        DaciteConfig = dacite.Config(strict=True)
        return dacite.from_dict(KongConfig, d, config=DaciteConfig)
