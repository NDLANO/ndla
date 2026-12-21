import argparse
import json
import os
from argparse import Namespace
from collections.abc import Callable
from typing import Any, cast

from requests import Response

from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..command import Command
from ..exceptions import NdlaError
from ..ndla_utils import error_message, info_message, warning_message


def get_id_from_response(response: Response) -> str | None:
    def error() -> None:
        warning_message(
            f"Could not get new id from response with code {response.status_code} and '{response.text}'"
        )

    path = response.headers.get("Location")
    if not path:
        error()
        return None
    split = path.split("/")
    if len(split) < 1:
        error()
        return None

    return split[-1]


class MigrateSubject(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)
        self.mapping: Any = {}
        self.tax_mapping: dict[str, str] = {}
        self.from_env: str = self.args.from_environment
        self.to_env: str = self.args.to_environment
        self.dump_cli = TaxonomyApiClient(self.from_env)
        self.upload_cli = TaxonomyApiClient(self.to_env)
        self.subject_urn: str | None = self.args.subject_urn
        self.target_subject_urn: str | None = self.args.target_subject_urn
        self.keep_ids: bool = self.args.keep_ids
        self.dry_run: bool = self.args.dry_run

    def start(self) -> None:
        mapping_file = self.args.mapping_file
        if not mapping_file and not self.args.without_mapping_file:
            error_message(
                "You did not specify a mapping file. "
                "If you want to run without, use '-w' flag (You probably don't)."
            )
            return
        elif not self.args.without_mapping_file and not os.path.exists(mapping_file):
            error_message("Could not find specified mapping file.")
            return
        elif not self.args.without_mapping_file and os.path.exists(mapping_file):
            with open(mapping_file) as article_fobj:
                mapping_obj = json.load(article_fobj)

                if mapping_obj.get("from_env") != self.from_env:
                    warning_message(
                        f"From environment specified '{self.from_env}' "
                        + f"does not equal from environment from file '{mapping_obj.get('from_env')}'."
                    )

                if mapping_obj.get("to_env") != self.to_env:
                    warning_message(
                        f"To environment specified '{self.to_env}' "
                        + f"does not equal to environment from file '{mapping_obj.get('to_env')}'."
                    )

            self.mapping = {
                article["from_id"]: {
                    "to_id": article.get("to_id"),
                    "error": article.get("error"),
                }
                for article in mapping_obj["results"]
            }

        self.migrate_subject()

    def create_new_element(
        self, func: Callable[[dict[Any, Any]], Response], payload: dict[Any, Any]
    ) -> str | None:
        new_element_response = func(payload)

        if new_element_response.status_code == 409:
            # Resource already exists. Get existing resource id.
            resources = self.upload_cli.get_nodes(
                None, "false", payload["contentUri"]
            ).json()
            return cast(str | None, resources[0].get("id"))

        if new_element_response.status_code not in range(200, 300):
            error_message(
                f"Something went wrong when creating cloned element... {payload}"
            )
            return None

        return get_id_from_response(new_element_response)

    def migrate_subject(self) -> None:
        if self.subject_urn is None:
            error_message("You have forgot the subject urn. Shame!")
            return

        subject = self.dump_cli.get_node_tree(self.subject_urn)

        new_subject_urn = self.target_subject_urn
        if not new_subject_urn:
            new_subject_urn = self.subject_urn

        existing_subject = self.upload_cli.get_node(new_subject_urn)
        if existing_subject.status_code == 404:
            info_message(f"Creating new subject {subject.get('name')}")
            if not self.dry_run:
                if not self.keep_ids:
                    new_subject_id = self.create_new_element(
                        self.upload_cli.create_node,
                        {"name": subject.get("name"), "nodeType": "SUBJECT"},
                    )
                else:
                    new_subject_id = self.create_new_element(
                        self.upload_cli.create_node,
                        {
                            "id": self.subject_urn,
                            "name": subject.get("name"),
                            "nodeType": "SUBJECT",
                        },
                    )
                if not new_subject_id:
                    raise NdlaError(
                        "No id returned from creating new subject, this seems like a problem..."
                    )
                self.tax_mapping[subject["id"]] = new_subject_id
                self.upload_cli.update_metadata(
                    "nodes", new_subject_id, subject.get("metadata", {})
                )
        else:
            info_message(f"Updating subject {subject.get('name')}")
            if not self.dry_run:
                self.tax_mapping[subject["id"]] = new_subject_urn
                self.upload_cli.update_metadata(
                    "nodes", subject["id"], subject.get("metadata", {})
                )

        # recursive create/update topic and resources
        for node in subject.get("nodes", []):
            self._migrate_child(node)

    def _migrate_child(self, node: dict[Any, Any]) -> None:
        if not self.keep_ids:
            info_message(
                f"creating new node for {node.get('id')} {node.get('name')} {node.get('path')}"
            )
            if not self.dry_run:
                new_topic = self._clean_tax_element(node, True)
                node_connection = self.dump_cli.get_node_connection(
                    node["connectionId"]
                ).json()
                new_topic["contentUri"] = self._convert_content_uri(
                    new_topic.get("contentUri")
                )
                new_topic_id = self.create_new_element(
                    self.upload_cli.create_node, new_topic
                )
                node_connection["parentId"] = self.tax_mapping.get(
                    node_connection.get("parentId")
                )
                node_connection["childId"] = new_topic_id

                if not new_topic_id:
                    raise NdlaError(
                        "No id returned from creating new topic, this seems like a problem..."
                    )

                self.upload_cli.create_node_connection(node_connection)
                self.upload_cli.update_metadata(
                    "nodes", new_topic_id, node.get("metadata", {})
                )
                tax_mapping_id: str | None = node.get("id")
                if not new_topic_id:
                    raise NdlaError(
                        "No id returned from creating new topic, this seems like a problem..."
                    )
                if tax_mapping_id:
                    self.tax_mapping[tax_mapping_id] = new_topic_id
        else:
            topic_exists = self.upload_cli.get_node(node["id"])
            if topic_exists.status_code == 404:
                info_message(
                    f"creating topic {node.get('id')} {node.get('name')} {node.get('path')}"
                )
                new_topic = self._clean_tax_element(node, False)
                node_connection = self.dump_cli.get_node_connection(
                    node["connectionId"]
                ).json()
                if not self.dry_run:
                    new_topic["contentUri"] = self._convert_content_uri(
                        new_topic.get("contentUri")
                    )
                    self.upload_cli.create_node(new_topic)
                    self.upload_cli.create_node_connection(node_connection)
                    self.upload_cli.update_metadata(
                        "nodes", node["id"], node.get("metadata", {})
                    )
            else:
                info_message(
                    f"updating topic {node.get('id')} {node.get('name')} {node.get('path')}"
                )
                existing_topic = topic_exists.json()
                if not self.dry_run:
                    existing_topic["contentUri"] = self._convert_content_uri(
                        existing_topic.get("contentUri")
                    )
                    self.upload_cli.update_node(
                        existing_topic.get("id"), existing_topic
                    )
                    self.upload_cli.update_metadata(
                        "nodes",
                        existing_topic.get("id"),
                        existing_topic.get("metadata"),
                    )
            id_ = node.get("id")
            if id_:
                self.tax_mapping[id_] = id_

        # Migrate children
        for child in node.get("nodes", []):
            self._migrate_child(child)
        # Migrate resources
        for resource in node.get("resources", []):
            self._migrate_resource(resource)

    def _migrate_resource(self, resource: dict[Any, Any]) -> None:
        if not self.keep_ids:
            info_message(
                f"creating resource {resource.get('id')} {resource.get('name')} {resource.get('path')}"
            )
            if not self.dry_run:
                new_resource = self._clean_tax_element(resource, True)
                topic_connection = self.dump_cli.get_node_connection(
                    resource["connectionId"]
                ).json()
                new_resource["contentUri"] = self._convert_content_uri(
                    resource.get("contentUri")
                )
                new_resource_id = self.create_new_element(
                    self.upload_cli.create_node, new_resource
                )
                resource_id = resource.get("id")
                if not new_resource_id:
                    raise NdlaError(
                        "No id returned from creating new resource, this seems like a problem..."
                    )
                if resource_id:
                    self.tax_mapping[resource_id] = new_resource_id
                topic_connection["parentId"] = self.tax_mapping.get(
                    topic_connection.get("parentId")
                )
                topic_connection["childId"] = new_resource_id
                self.upload_cli.create_node_connection(topic_connection)
                self.upload_cli.update_metadata(
                    "nodes", resource["id"], resource.get("metadata", {})
                )
                resource_id = resource.get("id")
                if resource_id:
                    self.tax_mapping[resource_id] = new_resource_id
        else:
            resource_exists = self.upload_cli.get_node(resource["id"])
            topic_connection = self.dump_cli.get_node_connection(
                resource["connectionId"]
            ).json()
            if resource_exists.status_code == 404:
                info_message(
                    f"creating resource {resource.get('id')} {resource.get('name')} {resource.get('path')}"
                )
                new_resource = self._clean_tax_element(resource, False)
                if not self.dry_run:
                    new_resource["contentUri"] = self._convert_content_uri(
                        new_resource.get("contentUri")
                    )
                    self.upload_cli.create_node(new_resource)
                    self.upload_cli.create_node_connection(topic_connection)
                    self.upload_cli.update_metadata(
                        "nodes", resource["id"], resource.get("metadata", {})
                    )
            else:
                info_message(
                    f"updating resource {resource.get('id')} {resource.get('name')} {resource.get('path')}"
                )
                existing_resource = resource_exists.json()
                if not self.dry_run:
                    existing_resource["contentUri"] = self._convert_content_uri(
                        resource.get("contentUri")
                    )
                    self.upload_cli.update_node(
                        existing_resource.get("id"), existing_resource
                    )
                    self.upload_cli.create_node_connection(topic_connection)
                    self.upload_cli.update_metadata(
                        "nodes",
                        existing_resource.get("id"),
                        existing_resource.get("metadata"),
                    )
            resource_id = resource.get("id")
            if resource_id:
                self.tax_mapping[resource_id] = resource_id

        if not self.dry_run:
            for resource_type in resource.get("resourceTypes", []):
                resource_id = self.tax_mapping.get(resource.get("id", ""))
                self.upload_cli.connect_resource_resourcetype(
                    {
                        "resourceId": resource_id,
                        "resourceTypeId": resource_type.get("id"),
                    }
                )

    def _convert_content_uri(self, content_uri: str | None) -> str | None:
        if content_uri is not None and "urn:article:" in content_uri:
            article_id = int(content_uri.replace("urn:article:", ""))
            article_mapping = self.mapping.get(article_id, {})
            if article_mapping.get("error"):
                return content_uri
            new_id = article_mapping.get("to_id")
            if new_id is not None:
                info_message(
                    f"changing contentUri from  urn:article:{article_id} to urn:article:{new_id}"
                )
                return f"urn:article:{new_id}"
        return content_uri

    @staticmethod
    def _clean_tax_element(element: dict[Any, Any], clean_id: bool) -> dict[Any, Any]:
        new_element = element.copy()
        if clean_id:
            new_element.pop("id", None)
        new_element.pop("nodes", None)
        new_element.pop("resources", None)
        new_element.pop("path", None)
        new_element.pop("paths", None)
        new_element.pop("rank", None)
        new_element.pop("primary", None)
        new_element.pop("parentId", None)
        new_element.pop("connectionId", None)
        new_element.pop("resourceTypes", None)
        return new_element

    @staticmethod
    def help() -> str:
        return "Migrate taxonomy subject between environments"

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = MigrateSubject.help()
        parser.add_argument("from_environment", help="Environment to get subject from.")
        parser.add_argument("to_environment", help="Environment to update subject in.")
        parser.add_argument(
            "mapping_file",
            help="Path to mapping file that includes mapping from old id to new id to use for contentUri.",
            nargs="?",
        )
        parser.add_argument(
            "--without-mapping-file",
            "-w",
            help="Skips converting contentUri by not supplying the mapping file.",
            action="store_true",
        )
        parser.add_argument("--subject-urn", "-s", help="taxonomy subject to migrate.")
        parser.add_argument(
            "--target_subject_urn",
            "-t",
            help="Taxonomy subject to migrate into. May be omitted.",
            nargs="?",
        )
        parser.add_argument(
            "--keep-ids",
            "-k",
            help="Keep the ids in new subject. If false, create new ids. Default false",
            action="store_true",
        )
        parser.add_argument(
            "--dry-run",
            "-d",
            help="Dry run. Do not create elements in to_environment.",
            action="store_true",
        )
