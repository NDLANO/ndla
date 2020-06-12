from .ApiClientBase import InternApiClientBase


class ConceptInternClient(InternApiClientBase):
    default_content_type = 'draft-concept'

    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "concept-api", 80, 30018)

    def do_concept_import(self, force=False):
        return self.post("/intern/import/concept", params={"forceUpdate": force})

    def do_listing_import(self, force=False):
        return self.post("/intern/import/listing", params={"forceUpdate": force})
