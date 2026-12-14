from typing import Any, cast

from requests.models import Response

from .ApiClientBase import InternApiClientBase


class TaxonomyApiClient(InternApiClientBase):
    def __init__(self, env: str, versionHash: Any = "default"):
        super().__init__(env, "taxonomy-api", dest_port=5000, local_port=5000)
        self.tax_path = "/v1"
        self.versionHash = versionHash

    def get_node(self, urn: str) -> Response:
        return self.get(
            f"{self.tax_path}/nodes/{urn}", headers={"versionHash": self.versionHash}
        )

    def create_node(self, node: dict[Any, Any]) -> Response:
        return self.post(
            f"{self.tax_path}/nodes",
            data=node,
            headers={"versionHash": self.versionHash},
        )

    def update_node(self, urn: str, node: dict[Any, Any]) -> Response:
        return self.put(
            f"{self.tax_path}/nodes/{urn}",
            node,
            timeout=10,
            headers={"versionHash": self.versionHash},
        )

    def get_nodes(
        self,
        nodeType: list[str] | None = None,
        includeContexts: str | None = None,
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
            headers={"versionHash": self.versionHash},
        )

    def get_child_nodes(
        self,
        urn: str,
        nodeType: list[str] | None = None,
        includeContexts: str | None = None,
        contentURI: str | None = None,
        recursive: str | None = "false",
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
            headers={"versionHash": self.versionHash},
        )

    def get_child_resources(
        self,
        urn: str,
        includeContexts: str | None = "false",
        contentURI: str | None = None,
        recursive: str | None = "false",
    ) -> Response:
        return self.get(
            f"{self.tax_path}/nodes/{urn}/resources",
            params={
                "includeContexts": includeContexts,
                "contentURI": contentURI,
                "recursive": recursive,
            },
            headers={"versionHash": self.versionHash},
        )

    def get_node_connection(self, urn: str) -> Response:
        return self.get(
            f"{self.tax_path}/node-connections/{urn}",
            headers={"versionHash": self.versionHash},
        )

    def get_node_connections(self) -> Response:
        return self.get(
            f"{self.tax_path}/node-connections",
            headers={"versionHash": self.versionHash},
        )

    def create_node_connection(self, connection: dict[Any, Any]) -> Response:
        return self.post(
            f"{self.tax_path}/node-connections",
            data=connection,
            headers={"versionHash": self.versionHash},
        )

    def update_metadata(
        self, type: str, urn: str, metadata: dict[Any, Any]
    ) -> Response:
        return self.put(
            f"{self.tax_path}/{type}/{urn}/metadata",
            metadata,
            headers={"versionHash": self.versionHash},
        )

    def get_translations(self, type: str, urn: str) -> Response:
        return self.get(
            f"{self.tax_path}/{type}/{urn}/translations/",
            headers={"versionHash": self.versionHash},
        )

    def update_translation(
        self, type: str, urn: str, language: str, name: str
    ) -> Response:
        return self.put(
            f"{self.tax_path}/{type}/{urn}/translations/{language}",
            data={"name": name},
            timeout=10,
            headers={"versionHash": self.versionHash},
        )

    def delete_translation(self, type: str, urn: str, language: str) -> Response:
        print(f"delete lang {language} for type {type} with urn {urn}")
        return self.delete(
            f"{self.tax_path}/{type}/{urn}/translations/{language}",
            headers={"versionHash": self.versionHash},
        )

    def get_node_tree(self, urn: str) -> dict[Any, Any]:
        root = self.get_node(urn).json()
        children = self.get_child_nodes(
            urn, nodeType=["TOPIC"], recursive="true"
        ).json()
        resources = self.get_child_resources(urn, recursive="true").json()

        root_children = [child for child in children if child.get("parentId") == urn]
        for child in root_children:
            self._recursive_add_nodes(child, children, resources)
        root["nodes"] = root_children
        return cast(dict[Any, Any], root)

    def _recursive_add_nodes(
        self, parent: dict[Any, Any], children: list[Any], resources: list[Any]
    ) -> None:
        localchildren = [
            child for child in children if child.get("parentId") == parent.get("id")
        ]
        localresources = [
            resource
            for resource in resources
            if resource.get("parentId") == parent.get("id")
        ]
        parent["nodes"] = localchildren
        parent["resources"] = localresources
        for child in localchildren:
            self._recursive_add_nodes(child, children, resources)

    def connect_resource_resourcetype(self, connection: dict[Any, Any]) -> Response:
        return self.post(
            f"{self.tax_path}/resource-resourcetypes",
            data=connection,
            headers={"versionHash": self.versionHash},
        )
