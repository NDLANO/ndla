from dataclasses import dataclass, field


@dataclass
class JWTConfiguration:
    alg: str
    lifetime_in_seconds: int
    secret_encoded: bool


@dataclass
class Scopes:
    alg: str


@dataclass
class ClientResponse:
    client_id: str
    tenant: str
    name: str
    app_type: str | None
    jwt_configuration: JWTConfiguration | None
    token_endpoint_auth_method: str | None
    grant_types: list[str] = field(default_factory=list)
    callbacks: list[str] | None = field(default_factory=list)
    description: str | None = None
    allowed_origins: list[str] | None = None
    web_origins: list[str] | None = None
    allowed_logout_urls: list[str] | None = None
    scopes: Scopes | None = None

    @property
    def jwt_configuration_alg(self) -> str | None:
        if not self.jwt_configuration:
            return None
        return self.jwt_configuration.alg

    @property
    def jwt_configuration_lifetime_in_seconds(self) -> int | None:
        if not self.jwt_configuration:
            return None
        return self.jwt_configuration.lifetime_in_seconds


@dataclass
class ClientGrantResponse:
    id: str
    client_id: str
    audience: str
    scope: list[str]

    def __repr__(self) -> str:
        return f"ClientGrantResponse(grant_api={self.audience}, scope={self.scope})"

    def __hash__(self) -> int:
        return hash(self.__repr__())
