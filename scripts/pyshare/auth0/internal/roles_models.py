from dataclasses import dataclass

from mypy_extensions import TypedDict


@dataclass
class RoleResponse:
    id: str
    name: str
    description: str


PermissionDict = TypedDict(
    "PermissionDict",
    {
        "permission_name": str,
        "resource_server_identifier": str,
    },
)


@dataclass
class PermissionResponse:
    permission_name: str
    resource_server_identifier: str

    def to_dict(self) -> PermissionDict:
        return {
            "permission_name": self.permission_name,
            "resource_server_identifier": self.resource_server_identifier,
        }
