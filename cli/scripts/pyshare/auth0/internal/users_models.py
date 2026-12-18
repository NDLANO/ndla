from dataclasses import dataclass


@dataclass
class RoleUser:
    user_id: str
    picture: str | None
    name: str
    email: str


@dataclass
class RoleUserPage:
    total: int
    users: list[RoleUser]


@dataclass
class AppMetadata:
    ndla_id: str
    permissions: list[str] | None
    isOrWasEdUser: bool | None
    roles: list[str] | None


@dataclass
class EmailUser:
    user_id: str | None
    email: str
    email_verified: bool | None
    username: str | None
    nickname: str | None
    phone_number: str | None
    phone_verified: bool | None
    name: str
    given_name: str | None
    family_name: str | None
    app_metadata: AppMetadata


@dataclass
class SearchUserPage:
    start: int
    limit: int
    length: int | None
    total: int
    users: list[EmailUser]
