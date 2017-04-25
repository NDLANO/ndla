from ApiClientBase import ApiClientBase, InternApiClientBase
from ..ndla_utils import fail_with_message

class LearningpathInternApiClient(InternApiClientBase):
    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "learningpath-api", 80, 30008)

    def get_new_id_from_old(self, old_id):
        return self.get("/intern/id/{}".format(old_id))

    def import_learningpaths(self):
        return self.post("/intern/import", None)
