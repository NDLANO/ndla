from .ApiClientBase import InternApiClientBase
from requests.models import Response


class TaxonomyApiClient(InternApiClientBase):
    def __init__(self, env: str):
        super().__init__(env, "taxonomy-api", dest_port=5000, local_port=30030)
        self.tax_path = "/v1"

    def get_node(self, urn: str) -> Response:
        return self.get(f"{self.tax_path}/nodes/{urn}")

    def create_node(self, node: dict) -> Response:
        return self.post(f"{self.tax_path}/nodes", data=node)

    def update_node(self, urn: str, node: dict) -> Response:
        return self.put(f"{self.tax_path}/nodes/{urn}", node, timeout=10)

    def get_nodes(
        self,
        nodeType: list | None = None,
        includeContexts: bool = False,
        contentURI: str | None = None,
    ) -> Response:
        if nodeType is None:
            nodeType = []
        return self.get(
            f"{self.tax_path}/nodes",
            params={
                "nodeType": nodeType,
                "includeContexts": includeContexts,
                "contentURI": contentURI,
            },
        )

    def get_child_nodes(
        self,
        urn: str,
        nodeType: list | None = None,
        includeContexts: bool = False,
        contentURI: str | None = None,
        recursive: bool = False,
    ) -> Response:
        if nodeType is None:
            nodeType = []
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
        self,
        urn: str,
        includeContexts: bool = False,
        contentURI: str | None = None,
        recursive: bool = False,
    ) -> Response:
        return self.get(
            f"{self.tax_path}/nodes/{urn}/resources",
            params={
                "includeContexts": includeContexts,
                "contentURI": contentURI,
                "recursive": recursive,
            },
        )

    def get_node_connection(self, urn: str) -> Response:
        return self.get(f"{self.tax_path}/node-connections/{urn}")

    def get_node_connections(self) -> Response:
        return self.get(f"{self.tax_path}/node-connections")

    def create_node_connection(self, connection: dict) -> Response:
        return self.post(f"{self.tax_path}/node-connections/", data=connection)

    def update_metadata(self, type: str, urn: str, metadata: dict) -> Response:
        return self.put(f"{self.tax_path}/{type}/{urn}/metadata", metadata)

    def get_translations(self, type: str, urn: str) -> Response:
        return self.get(f"{self.tax_path}/{type}/{urn}/translations/")

    def update_translation(
        self, type: str, urn: str, language: str, name: str
    ) -> Response:
        return self.put(
            f"{self.tax_path}/{type}/{urn}/translations/{language}",
            data={"name": name},
            timeout=10,
        )

    def delete_translation(self, type: str, urn: str, language: str) -> Response:
        print(f"delete lang {language} for type {type} with urn {urn}")
        return self.delete(f"{self.tax_path}/{type}/{urn}/translations/{language}")

    def get_node_tree(self, urn: str) -> dict:
        root = self.get_node(urn).json()
        children = self.get_child_nodes(urn, recursive=True).json()
        resources = self.get_child_resources(urn, recursive=True).json()

        root_children = [child for child in children if child.get("parentId") == urn]
        for child in root_children:
            self._recursive_add_nodes(child, children, resources)
        root["nodes"] = root_children
        return root

    def _recursive_add_nodes(
        self, parent: dict, children: list, resources: list
    ) -> None:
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
    def get_resources_by_content_uri(self, content_uri: str) -> dict:
        return self.get(f"{self.tax_path}/resources?contentURI={content_uri}").json()

    def connect_resource_resourcetype(self, connection: dict) -> Response:
        return self.post(f"{self.tax_path}/resource-resourcetypes", data=connection)

    def get_subject(self, urn: str) -> Response:
        return self.get(f"{self.tax_path}/subjects/{urn}")

    def update_subject_metadata(self, urn: str, metadata: dict) -> Response:
        return self.put(f"{self.tax_path}/subjects/{urn}/metadata", metadata)
