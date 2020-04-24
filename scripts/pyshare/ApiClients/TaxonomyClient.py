from .ApiClientBase import ApiClientBase


class TaxonomyApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)
        self.__env = env

    def get_resource(self, urn):
        return self.get("/taxonomy/v1/resources/{}".format(urn))

    def get_resources(self):
        return self.get("/taxonomy/v1/resources").json()

    def get_resource_resourcetypes(self):
        return self.get("/taxonomy/v1/resource-resourcetypes").json()

    def update_resource(self, urn, resource):
        return self.put("/taxonomy/v1/resources/{}".format(urn), resource, timeout=10)

    def put_resource_translation(self, urn, language, name):
        return self.put("/taxonomy/v1/resources/{id}/translations/{lang}".format(id=urn, lang=language), data={
            "name": name
        }, timeout=10)

    def put_topic_translation(self, urn, language, name):
        return self.put("/taxonomy/v1/topics/{id}/translations/{lang}".format(id=urn, lang=language), data={
            "name": name
        }, timeout=10)

    def get_resource_translations(self, urn):
        return self.get("/taxonomy/v1/resources/{id}/translations/".format(id=urn))

    def get_topic_translations(self, urn):
        return self.get("/taxonomy/v1/topics/{id}/translations/".format(id=urn))

    def delete_resource_translation(self, urn, language):
        print("delete lang {} for urn {}".format(language, urn))
        return self.delete("/taxonomy/v1/resources/{id}/translations/{lang}".format(id=urn, lang=language))

    def delete_topic_translation(self, urn, language):
        print("delete lang {} for urn {}".format(language, urn))
        return self.delete("/taxonomy/v1/topics/{id}/translations/{lang}".format(id=urn, lang=language))

    def get_topics(self):
        return self.get("/taxonomy/v1/topics").json()

    def get_topic(self, urn):
        return self.get("/taxonomy/v1/topics/{}".format(urn))

    def update_topic(self, urn, topic):
        return self.put("/taxonomy/v1/topics/{}".format(urn), topic)

    def get_subjects(self):
        return self.get("/taxonomy/v1/subjects/?includeMetadata=true")

    def get_subject_resources(self, urn):
        return self.get("/taxonomy/v1/subjects/{}/resources/?includeMetadata=true".format(urn))

    def get_subject_topics(self, urn):
        return self.get("/taxonomy/v1/subjects/{}/topics?recursive=true&includeMetadata=true".format(urn))

    def update_subject(self, urn, data):
        return self.put("/taxonomy/v1/subjects/{}".format(urn), data)

    def get_subject_filters(self, urn):
        return self.get("/taxonomy/v1/subjects/{}/filters".format(urn))
