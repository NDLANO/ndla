from ApiClientBase import ApiClientBase
from ..ndla_utils import fail_with_message

class TaxonomyApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)
        self.__env = env

    def get_resource(self, id):
        return self.get("/taxonomy/v1/resources/{}".format(id))

    def get_resources(self):
        return self.get("/taxonomy/v1/resources").json()

    def get_resource_resourcetypes(self):
        return self.get("/taxonomy/v1/resource-resourcetypes").json()

    def update_resource(self, id, resource):
        return self.put("/taxonomy/v1/resources/{}".format(id), resource)

    def put_resource_translation(self, id, language, name):
        return self.put("/taxonomy/v1/resources/{id}/translations/{lang}".format(id=id, lang=language), data={
            "name": name
        })

    def put_topic_translation(self, id, language, name):
        return self.put("/taxonomy/v1/topics/{id}/translations/{lang}".format(id=id, lang=language), data={
            "name": name
        })

    def get_topics(self):
        return self.get("/taxonomy/v1/topics").json()

    def get_topic(self, id):
        return self.get("/taxonomy/v1/topics/{}".format(id))

    def update_topic(self, id, topic):
        return self.put("/taxonomy/v1/topics/{}".format(id), topic)

    def get_subjects(self):
        return self.get("/taxonomy/v1/subjects/")

    def update_subject(self, id, data):
        return self.put("/taxonomy/v1/subjects/{}".format(id), data)
