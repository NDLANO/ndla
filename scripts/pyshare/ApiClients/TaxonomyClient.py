from .ApiClientBase import InternApiClientBase
from requests.models import Response


class TaxonomyApiClient(InternApiClientBase):
    def __init__(self, env):
        super().__init__(env, "taxonomy-api", dest_port=5000, local_port=30030)
        self.tax_path = "/v1"

    def get_node(self, urn):
        return self.get(f"{self.tax_path}/nodes/{urn}")

    def create_node(self, node):
        return self.post(f"{self.tax_path}/nodes", data=node)

    def update_node(self, urn, node):
        return self.put(f"{self.tax_path}/nodes/{urn}", node, timeout=10)

    def get_nodes(self, nodeType=[], includeContexts=False, contentURI=None):
        return self.get(
            f"{self.tax_path}/nodes",
            params={
                "nodeType": nodeType,
                "includeContexts": includeContexts,
                "contentURI": contentURI,
            },
        )

    def get_child_nodes(
        self, urn, nodeType=[], includeContexts=False, contentURI=None, recursive=False
    ):
        return self.get(
            f"{self.tax_path}/nodes/{urn}/nodes",
            params={
                "nodeType": nodeType,
                "includeContexts": includeContexts,
                "contentURI": contentURI,
                "recursive": recursive,
            },
        )

    def get_child_resources(
        self, urn, includeContexts=False, contentURI=None, recursive=False
    ):
        return self.get(
            f"{self.tax_path}/nodes/{urn}/resources",
            params={
                "includeContexts": includeContexts,
                "contentURI": contentURI,
                "recursive": recursive,
            },
        )

    def get_node_connection(self, urn):
        return self.get(f"{self.tax_path}/node-connections/{urn}")

    def get_node_connections(self):
        return self.get(f"{self.tax_path}/node-connections")

    def create_node_connection(self, connection):
        return self.post(f"{self.tax_path}/node-connections/", data=connection)

    def update_metadata(self, type, urn, metadata):
        return self.put(f"{self.tax_path}/{type}/{urn}/metadata", metadata)

    def get_translations(self, type, urn):
        return self.get(f"{self.tax_path}/{type}/{urn}/translations/")

    def update_translation(self, type, urn, language, name):
        return self.put(
            f"{self.tax_path}/{type}/{urn}/translations/{language}",
            data={"name": name},
            timeout=10,
        )

    def delete_translation(self, type, urn, language):
        print(f"delete lang {language} for type {type} with urn {urn}")
        return self.delete(f"{self.tax_path}/{type}/{urn}/translations/{language}")

    def get_node_tree(self, urn):
        root = self.get_node(urn).json()
        children = self.get_child_nodes(urn, recursive=True).json()
        resources = self.get_child_resources(urn, recursive=True).json()

        root_children = [child for child in children if child.get("parentId") == urn]
        for child in root_children:
            self._recursive_add_nodes(child, children, resources)
        root["nodes"] = root_children
        return root

    def _recursive_add_nodes(self, parent, children, resources):
        children = [
            child for child in children if child.get("parentId") == parent.get("id")
        ]
        resources = [
            resource
            for resource in resources
            if resource.get("parentId") == parent.get("id")
        ]
        parent["nodes"] = children
        parent["resources"] = resources
        for child in children:
            self._recursive_add_nodes(child, children, resources)

    # TODO: Following to be deleted later
    def get_resource(self, urn):
        return self.get(f"{self.tax_path}/resources/{urn}")

    def create_resource(self, resource):
        return self.post(f"{self.tax_path}/resources/", data=resource)

    def get_resources(self):
        return self.get(f"{self.tax_path}/resources").json()

    def get_resources_by_content_uri(self, content_uri):
        return self.get(f"{self.tax_path}/resources?contentURI={content_uri}").json()

    def get_resource_resourcetypes(self):
        return self.get(f"{self.tax_path}/resource-resourcetypes").json()

    def connect_resource_resourcetype(self, connection):
        return self.post(f"{self.tax_path}/resource-resourcetypes", data=connection)

    def update_resource(self, urn, resource):
        return self.put(f"{self.tax_path}/resources/{urn}", resource, timeout=10)

    def update_resource_metadata(self, urn, metadata):
        return self.put(f"{self.tax_path}/resources/{urn}/metadata", metadata)

    def create_resource_filter(self, connection):
        return self.post(f"{self.tax_path}/resource-filters/", data=connection)

    def put_resource_translation(self, urn, language, name):
        return self.put(
            f"{self.tax_path}/resources/{urn}/translations/{language}",
            data={"name": name},
            timeout=10,
        )

    def put_topic_translation(self, urn, language, name):
        return self.put(
            f"{self.tax_path}/topics/{urn}/translations/{language}",
            data={"name": name},
            timeout=10,
        )

    def get_resource_translations(self, urn):
        return self.get(f"{self.tax_path}/resources/{urn}/translations/")

    def get_topic_translations(self, urn):
        return self.get(f"{self.tax_path}/topics/{urn}/translations/")

    def delete_resource_translation(self, urn, language):
        print(f"delete lang {language} for urn {urn}")
        return self.delete(f"{self.tax_path}/resources/{urn}/translations/{language}")

    def delete_topic_translation(self, urn, language):
        print("delete lang {} for urn {}".format(language, urn))
        return self.delete(f"{self.tax_path}/topics/{urn}/translations/{language}")

    def get_topics(self):
        return self.get(f"{self.tax_path}/topics").json()

    def get_topic(self, urn):
        return self.get(f"{self.tax_path}/topics/{urn}")

    def create_topic(self, topic):
        return self.post(f"{self.tax_path}/topics/", data=topic)

    def get_topic_subtopic(self, urn):
        return self.get(f"{self.tax_path}/topic-subtopics/{urn}")

    def connect_topic_subtopic(self, connection):
        return self.post(f"{self.tax_path}/topic-subtopics/", data=connection)

    def update_topic(self, urn, topic):
        return self.put(f"{self.tax_path}/topics/{urn}", topic)

    def update_topic_metadata(self, urn, metadata):
        return self.put(f"{self.tax_path}/topics/{urn}/metadata", metadata)

    def get_topic_resource(self, urn):
        return self.get(f"{self.tax_path}/topic-resources/{urn}")

    def connect_topic_resource(self, connection):
        return self.post(f"{self.tax_path}/topic-resources/", data=connection)

    def create_topic_filter(self, connection):
        return self.post(f"{self.tax_path}/topic-filters/", data=connection)

    def get_filter(self, urn):
        return self.get(f"{self.tax_path}/filters/{urn}")

    def create_filter(self, tax_filter):
        return self.post(f"{self.tax_path}/filters/", data=tax_filter)

    def get_subject(self, urn):
        return self.get(f"{self.tax_path}/subjects/{urn}")

    def get_subject_translations(self, urn) -> Response:
        return self.get(f"{self.tax_path}/subjects/{urn}/translations")

    def put_subject_translation(self, urn, language, name):
        return self.put(
            f"{self.tax_path}/subjects/{urn}/translations/{language}", data={name: name}
        )

    def create_subject(self, subject):
        return self.post(f"{self.tax_path}/subjects/", data=subject)

    def get_subject_topic(self, urn):
        return self.get(f"{self.tax_path}/subject-topics/{urn}")

    def connect_subject_topic(self, connection):
        return self.post(f"{self.tax_path}/subject-topics/", data=connection)

    def get_subjects(self):
        return self.get(f"{self.tax_path}/subjects/")

    def get_subject_resources(self, urn):
        return self.get(f"{self.tax_path}/subjects/{urn}/resources/")

    def get_subject_topics(self, urn, is_recursive=True):
        recursive = "?recursive=true" if is_recursive else ""
        return self.get(f"{self.tax_path}/subjects/{urn}/topics{recursive}")

    def update_subject(self, urn, data):
        return self.put(f"{self.tax_path}/subjects/{urn}", data)

    def update_subject_metadata(self, urn, metadata):
        return self.put(f"{self.tax_path}/subjects/{urn}/metadata", metadata)

    def get_subject_filters(self, urn):
        return self.get(f"{self.tax_path}/subjects/{urn}/filters")

    def get_subject_tree(self, urn):
        subject = self.get_subject(urn).json()
        filters = self.get_subject_filters(urn).json()
        topics = self.get_subject_topics(urn).json()
        resources = self.get_subject_resources(urn).json()

        self._pick_correct_path(topics, urn)
        self._pick_correct_path(resources, urn)

        root_topics = [topic for topic in topics if topic.get("parent") == urn]
        for topic in root_topics:
            self._add_topics_to_topic(topic, topics, resources)
        subject["topics"] = root_topics
        subject["filters"] = filters
        return subject

    def _add_topics_to_topic(self, parent, topics, resources):
        child_topics = [
            topic for topic in topics if topic.get("parent") == parent.get("id")
        ]
        child_resources = [
            resource
            for resource in resources
            if resource.get("parentId") == parent.get("id")
            or resource.get("nodeId") == parent.get("id")
        ]
        parent["topics"] = child_topics
        parent["resources"] = child_resources
        for topic in child_topics:
            self._add_topics_to_topic(topic, topics, resources)

    def _pick_correct_path(self, elements, urn):
        for element in elements:
            paths = element.get("paths", [element.get("path")])
            for path in paths:
                if path.split("/")[1] == urn:
                    element["path"] = path
                    break
