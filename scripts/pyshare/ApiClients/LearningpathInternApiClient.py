from ApiClientBase import InternApiClientBase


class LearningpathInternApiClient(InternApiClientBase):
    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "learningpath-api", 80, 30008)

    def get_new_id_from_old(self, old_id):
        return self.get("/intern/id/{}".format(old_id))

    def import_learningpaths(self):
        return self.post("/intern/import", None)

    def import_learningpath(self, node_id):
        response = self.post("/intern/import/{}".format(node_id), None)
        if response.status_code == 200:
            return response.json()
        raise Exception(u"Failed to import node {}: HTTP status code={}, message from server={}".format(
            node_id, response.status_code, response.text))

    def get_title(self, id, lang):
        c = self.get("/learningpath-api/v2/learningpaths/{}?language={}".format(id, lang))
        if c.status_code == 200:
            return c.json().get("title", {}).get("title", None)
        return None
