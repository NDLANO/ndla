from dataclasses import dataclass

from ..models import SupportedTrigger


@dataclass
class ActionResponse:
    id: str
    name: str
    supported_triggers: list[SupportedTrigger]
    status: str


@dataclass
class ActionPageResponse:
    total: int
    actions: list[ActionResponse]
    per_page: int | None
    page: int | None
