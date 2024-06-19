from dataclasses import dataclass


@dataclass
class RoleResponse:
    id: str
    name: str
    description: str
