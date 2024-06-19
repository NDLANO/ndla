from dataclasses import dataclass, field
from typing import List, Optional, Dict


@dataclass
class OIDCLogoutInitiators:
    mode: str
    selected_initiators: List[str]


@dataclass
class OIDCLogout:
    backchannel_logout_urls: List[str]
    backchannel_logout_initiators: Optional[OIDCLogoutInitiators] = None


@dataclass
class JWTConfiguration:
    alg: str
    lifetime_in_seconds: int
    secret_encoded: bool


@dataclass
class Scopes:
    alg: str


@dataclass
class SigningKeys:
    pkcs7: str
    cert: str
    subject: str


@dataclass
class EncryptionKey:
    pub: str
    cert: str
    subject: str


@dataclass
class Addon:
    principal: str | None
    role: str
    lifetime_in_seconds: int


@dataclass
class AzureSB:
    namespace: str
    sasKeyName: str
    sasKey: str
    entityPath: str
    expiration: int


@dataclass
class RMS:
    url: str


@dataclass
class SalesforceAPI:
    clientid: str
    principal: str
    communityName: str
    community_url_section: str


@dataclass
class Salesforce(SalesforceAPI):
    entity_id: str


@dataclass
class Layer:
    providerId: str
    keyId: str
    privateKey: str
    principal: Optional[str] = None
    expiration: Optional[int] = 5


@dataclass
class SapAPI:
    clientid: str
    usernameAttribute: str
    tokenEndpointUrl: str
    scope: str
    servicePassword: str
    nameIdentifierFormat: str


@dataclass
class SpringCM:
    acsurl: str


@dataclass
class WAMS:
    masterkey: str


@dataclass
class Zendesk:
    accountName: str


@dataclass
class SSOIntegration:
    name: str
    version: str


@dataclass
class Zoom:
    account: str
    sso_integration: Optional[SSOIntegration] = None


@dataclass
class ClientMetadata:
    metadata: Dict[str, str]


@dataclass
class Android:
    app_package_name: str
    sha256_cert_fingerprints: List[str]


@dataclass
class IOS:
    team_id: str
    app_bundle_identifier: str


@dataclass
class Mobile:
    android: Optional[Android] = None
    ios: Optional[IOS] = None


@dataclass
class RefreshToken:
    rotation_type: str
    expiration_type: str
    leeway: Optional[int] = None
    token_lifetime: Optional[int] = None
    infinite_token_lifetime: Optional[bool] = None
    idle_token_lifetime: Optional[int] = None
    infinite_idle_token_lifetime: Optional[bool] = None


@dataclass
class Credentials:
    id: str


@dataclass
class PrivateKeyJWT:
    credentials: List[Credentials]


@dataclass
class TLSClientAuth:
    credentials: List[Credentials]


@dataclass
class SelfSignedTLSClientAuth:
    credentials: List[Credentials]


@dataclass
class SignedRequestObject:
    required: bool
    credentials: List[Credentials]


@dataclass
class ClientAuthenticationMethods:
    private_key_jwt: Optional[PrivateKeyJWT] = None
    tls_client_auth: Optional[TLSClientAuth] = None
    self_signed_tls_client_auth: Optional[SelfSignedTLSClientAuth] = None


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
    description: Optional[str] = None
    allowed_origins: Optional[List[str]] = None
    web_origins: Optional[List[str]] = None
    allowed_logout_urls: Optional[List[str]] = None
    scopes: Optional[Scopes] = None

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
