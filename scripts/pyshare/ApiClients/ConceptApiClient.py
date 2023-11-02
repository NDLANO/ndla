from .ApiClientBase import InternApiClientBase, ApiClientBase


class ConceptInternClient(InternApiClientBase):
    default_content_type = 'draft-concept'

    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "concept-api", 80, 30018)

    def do_concept_import(self, force=False):
        return self.post("/intern/import/concept", params={"forceUpdate": force})

    def do_listing_import(self, force=False):
        return self.post("/intern/import/listing", params={"forceUpdate": force})


class ConceptApiClient(ApiClientBase):
    def create_concept(self, concept):
        return self.post("/concept-api/v1/drafts/", data=concept)

    def update_concept(self, concept_id, concept):
        return self.patch(f"/concept-api/v1/drafts/{concept_id}", data=concept)

    def update_status(self, concept_id, status):
        return self.put(f"/concept-api/v1/drafts/{concept_id}/status/{status}", data={})

