from typing import Any

from requests import Response

from .ApiClientBase import InternApiClientBase, ApiClientBase


class ConceptInternClient(InternApiClientBase):
    default_content_type = "draft-concept"

    def __init__(self, env: str):
        InternApiClientBase.__init__(self, env, "concept-api", 80, 30018)

    def do_concept_import(self, force: bool = False) -> Response:
        return self.post("/intern/import/concept", params={"forceUpdate": force})

    def do_listing_import(self, force: bool = False) -> Response:
        return self.post("/intern/import/listing", params={"forceUpdate": force})

    def get_concept_dump(self, concept_id: int) -> Response:
        return self.get(f"/intern/dump/draft-concept/{concept_id}" )


class ConceptApiClient(ApiClientBase):
    def create_concept(self, concept: dict[Any, Any]) -> Response:
        return self.post("/concept-api/v1/drafts/", data=concept)

    def update_concept(self, concept_id: int, concept: dict[Any, Any]) -> Response:
        return self.patch(f"/concept-api/v1/drafts/{concept_id}", data=concept)

    def update_status(self, concept_id: int, status: str) -> Response:
        return self.put(f"/concept-api/v1/drafts/{concept_id}/status/{status}", data={})
