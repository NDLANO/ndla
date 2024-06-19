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


@dataclass
class TriggerResponse:
    id: str
    version: str
    status: str
    runtimes: list[str]
    default_runtime: str | None


@dataclass
class TriggerPageResponse:
    triggers: list[TriggerResponse]


@dataclass
class TriggerBindingRef:
    type: str
    value: str


@dataclass
class TriggerBindingSecret:
    name: str
    value: str


@dataclass
class TriggerBinding:
    ref: TriggerBindingRef
    display_name: str | None


@dataclass
class UpdateTriggerBindingBody:
    bindings: list[TriggerBinding]
