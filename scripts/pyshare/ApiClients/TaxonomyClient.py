from .ApiClientBase import ApiClientBase


class TaxonomyApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)
        self.__env = env
        self.base_url = "/taxonomy/v1"

    def get_resource(self, urn):
        return self.get(f"{self.base_url}/resources/{urn}")

    def get_resources(self):
        return self.get(f"{self.base_url}/resources").json()

    def get_resource_resourcetypes(self):
        return self.get(f"{self.base_url}/resource-resourcetypes").json()

    def update_resource(self, urn, resource):
        return self.put(f"{self.base_url}/resources/{urn}", resource, timeout=10)

    def put_resource_translation(self, urn, language, name):
        return self.put(f"{self.base_url}/resources/{urn}/translations/{language}", data={
            "name": name
        }, timeout=10)

    def put_topic_translation(self, urn, language, name):
        return self.put(f"{self.base_url}/topics/{urn}/translations/{language}", data={
            "name": name
        }, timeout=10)

    def get_resource_translations(self, urn):
        return self.get(f"{self.base_url}/resources/{urn}/translations/")

    def get_topic_translations(self, urn):
        return self.get(f"{self.base_url}/topics/{urn}/translations/")

    def delete_resource_translation(self, urn, language):
        print(f"delete lang {language} for urn {urn}")
        return self.delete(f"{self.base_url}/resources/{urn}/translations/{language}")

    def delete_topic_translation(self, urn, language):
        print("delete lang {} for urn {}".format(language, urn))
        return self.delete(f"{self.base_url}/topics/{urn}/translations/{language}")

    def get_topics(self):
        return self.get(f"{self.base_url}/topics").json()

    def get_topic(self, urn):
        return self.get(f"{self.base_url}/topics/{urn}")

    def create_topic(self, topic):
        return self.post(f"{self.base_url}/topics/", data=topic)

    def get_topic_subtopic(self, urn):
        return self.get(f"{self.base_url}/topic-subtopics/{urn}")

    def create_topic_subtopic(self, connection):
        return self.post(f"{self.base_url}/topic-subtopics/", data=connection)

    def update_topic(self, urn, topic):
        return self.put(f"{self.base_url}/topics/{urn}", topic)

    def get_filter(self, urn):
        return self.get(f"{self.base_url}/filters/{urn}")

    def create_filter(self, tax_filter):
        return self.post(f"{self.base_url}/filters/", data=tax_filter)

    def get_subject(self, urn):
        return self.get(f"{self.base_url}/subjects/{urn}?includeMetadata=true")

    def get_subject_topic(self, urn):
        return self.get(f"{self.base_url}/subject-topics/{urn}")

    def create_subject_topic(self, connection):
        return self.post(f"{self.base_url}/subject-topics/", data=connection)

    def get_subjects(self):
        return self.get(f"{self.base_url}/subjects/?includeMetadata=true")

    def get_subject_resources(self, urn):
        return self.get(f"{self.base_url}/subjects/{urn}/resources/?includeMetadata=true")

    def get_subject_topics(self, urn):
        return self.get(f"{self.base_url}/subjects/{urn}/topics?recursive=true&includeMetadata=true")

    def update_subject(self, urn, data):
        return self.put(f"{self.base_url}/subjects/{urn}", data)

    def get_subject_filters(self, urn):
        return self.get(f"{self.base_url}/subjects/{urn}/filters")

    def get_subject_tree(self, urn):
        subject = self.get_subject(urn).json()
        filters = self.get_subject_filters(urn).json()
        topics = self.get_subject_topics(urn).json()
        resources = self.get_subject_resources(urn).json()

        root_topics = [topic for topic in topics if topic.get("parent") == urn]
        for topic in root_topics:
            self._add_topics_to_topic(topic, topics, resources)
        subject["topics"] = root_topics
        subject["filters"] = filters
        return subject

    def _add_topics_to_topic(self, parent, topics, resources):
        child_topics = [topic for topic in topics if topic.get("parent") == parent.get("id")]
        child_resources = [resource for resource in resources if resource.get("topicId") == parent.get("id")]
        parent["topics"] = child_topics
        parent["resources"] = child_resources
        for topic in child_topics:
            self._add_topics_to_topic(topic, topics, resources)