from typing import TypedDict


class PartialPublishPayload(TypedDict):
    articleIds: list[int]
    fields: list[str]
