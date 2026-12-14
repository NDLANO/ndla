from typing import TypedDict

PartialPublishPayload = TypedDict(
    "PartialPublishPayload", {"articleIds": list[int], "fields": list[str]}
)
