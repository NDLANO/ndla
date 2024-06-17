from dataclasses import dataclass
from typing import Any


@dataclass
class Scope:
    value: str
    description: str | None = None


@dataclass
class EncryptionKey:
    name: str
    alg: str
    kid: str
    pem: str


@dataclass
class TokenEncryption:
    format: str
    encryption_key: EncryptionKey


@dataclass
class ProofOfPossession:
    mechanism: str
    required: bool


@dataclass
class Client:
    token_encryption: TokenEncryption | None = None


@dataclass
class ResourceServerResponse:
    id: str
    name: str
    identifier: str
    scopes: list[Scope]
    signing_alg: str
    is_system: bool | None = None
    signing_secret: str | None = None
    allow_offline_access: bool | None = None
    skip_consent_for_verifiable_first_party_clients: bool | None = None
    token_lifetime: int | None = None
    token_lifetime_for_web: int | None = None
    enforce_policies: bool | None = None
    token_dialect: str | None = None
    client: Client | None = None
    consent_policy: str | None = None
    authorization_details: list[Any] | None = None
    proof_of_possession: ProofOfPossession | None = None

    def scope_dict(self) -> dict[str, str]:
        return {scope.value: scope.description or "" for scope in self.scopes}
