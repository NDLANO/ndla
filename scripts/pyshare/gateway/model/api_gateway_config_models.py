from dataclasses import dataclass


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
class KongConfig:
    services: dict[str, Service]
    kong: KongVersion
