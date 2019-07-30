from .ApiClientBase import InternApiClientBase


class ConceptInternClient(InternApiClientBase):
    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "concept-api", 80, 30018)

    def do_import(self, force=False):
        return self.post("/intern/import", params={"forceUpdate": force})
