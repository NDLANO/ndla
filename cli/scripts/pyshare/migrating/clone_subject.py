import argparse
from argparse import Namespace
from collections.abc import Callable
from typing import Any

from requests import Response

from ..ApiClients.DraftApiClient import DraftApiClient
from ..ApiClients.LearningpathInternApiClient import LearningpathApiClient
from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..command import Command
from ..exceptions import NdlaError
from ..ndla_utils import (
    error_message,
    info_message,
    milestone_message,
    warning_message,
)


def get_id_from_response(response: Response) -> str:
    path = response.headers.get("Location")
    if not path:
        msg = f"Could not get new id from response with code {response.status_code} and '{response.text}'"
        warning_message(msg)
        raise NdlaError(msg)
    split = path.split("/")
    if len(split) < 1:
        msg = f"Could not get new id from response with code {response.status_code} and '{response.text}'"
        warning_message(msg)
        raise NdlaError(msg)

    return split[-1]


def update_translations(
    type: str,
    urn: str,
    translations: list[Any],
    update_trans_func: Callable[[str, str, str, str], Response],
) -> None:
    for translation in translations:
        if all(k in translation for k in ["name", "language"]):
            res = update_trans_func(
                type, urn, translation["language"], translation["name"]
            )
            if res.status_code in range(200, 300):
                milestone_message(
                    f"\tSuccessfully updated translation '{translation['language']}' for '{urn}"
                )
        else:
            warning_message(
                f"Found invalid translation: '{translation}' when updating '{urn}'."
            )


class CloneSubject(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)

        self.env: str = self.args.environment
        self.tax_cli: TaxonomyApiClient = TaxonomyApiClient(self.env)
        self.draft_cli: DraftApiClient = DraftApiClient(self.env)
        self.learningpath_cli: LearningpathApiClient = LearningpathApiClient(self.env)
        self.subject_urn: str = self.args.subject_urn
        self.target_subject_urn: str | None = self.args.target_subject_urn
        self.dry_run: bool = self.args.dry_run

    def start(self) -> None:
        self.clone_subject()

    def create_new_subject(self, name: str) -> str | None:
        new_subject_response = self.tax_cli.create_node(
            {"name": name, "nodeType": "SUBJECT", "context": "true"}
        )

        if new_subject_response.status_code not in range(200, 300):
            error_message("Something went wrong when creating cloned subject...")
            return None

        return get_id_from_response(new_subject_response)

    def clone_subject(self) -> None:
        existing_subject = self.tax_cli.get_node_tree(self.subject_urn)
        new_subject_id = self.target_subject_urn

        info_message(f"Creating new subject {existing_subject.get('name')}")
        if not self.dry_run:
            if not new_subject_id:
                new_subject_id = self.create_new_subject(existing_subject["name"])
            else:
                target_sub = self.tax_cli.get_node(new_subject_id)
                if target_sub.status_code not in range(200, 300):
                    error_message(
                        f"Target subject urn '{new_subject_id}' got {target_sub.status_code} with body '{target_sub.text}' when fetching"
                    )
                    return

            if not new_subject_id:
                warning_message("Could not get id of cloned subject")
                return
            else:
                milestone_message(
                    f"\tCreated clone of '{self.subject_urn}' with new id '{new_subject_id}'"
                )

            self.tax_cli.update_metadata(
                "nodes", new_subject_id, existing_subject.get("metadata", {})
            )

            translations_resp = self.tax_cli.get_translations("nodes", self.subject_urn)
            if translations_resp.status_code not in range(200, 300):
                error_message(
                    "Something went wrong when fetching subject translations..."
                )
                return
            elif translations_resp.status_code == 404:
                translations = []
            else:
                translations = translations_resp.json()

            update_translations(
                "nodes", new_subject_id, translations, self.tax_cli.update_translation
            )

        # recursive create/update topic and resources
        for node in existing_subject.get("nodes", []):
            self._clone_node(node, new_subject_id)

    def _clone_node(self, node: dict[Any, Any], parent_id: str | None) -> None:
        info_message(
            f"Cloning node {node.get('id')} {node.get('name')} {node.get('path')}"
        )
        new_topic = self._clean_tax_element(node)
        new_topic.pop("id", None)  # Remove id field if it exists to create a clone
        created_topic_id = None

        translations_resp = self.tax_cli.get_translations("nodes", node["id"])
        if translations_resp.status_code not in range(200, 300):
            error_message("Something went wrong when fetching topic translations...")
            return
        elif translations_resp.status_code == 404:
            translations = []
        else:
            translations = translations_resp.json()

        connection = self.tax_cli.get_node_connection(node["connectionId"]).json()
        connection.pop("id", None)
        connection.pop("parentId", None)
        connection.pop("childId", None)

        if not self.dry_run:
            new_topic["contentUri"] = self._clone_content_uri(new_topic["contentUri"])
            created_topic = self.tax_cli.create_node(new_topic)

            created_topic_id = get_id_from_response(created_topic)

            update_translations(
                "nodes", created_topic_id, translations, self.tax_cli.update_translation
            )

            connection["parentId"] = parent_id
            connection["childId"] = created_topic_id

            self.tax_cli.create_node_connection(connection)
            self.tax_cli.update_metadata(
                "nodes", created_topic_id, node.get("metadata", {})
            )

            # Migrate subtopics
            for child in node.get("nodes", []):
                self._clone_node(child, created_topic_id)

            # Migrate resources
            for resource in node.get("resources", []):
                self._clone_resource(resource, created_topic_id)

    def _clone_resource(
        self, existing_resource: dict[Any, Any], parent_topic_id: str
    ) -> None:
        connection = self.tax_cli.get_node_connection(
            existing_resource["connectionId"]
        ).json()
        connection["parentId"] = parent_topic_id

        translations_resp = self.tax_cli.get_translations(
            "nodes", existing_resource["id"]
        )
        if translations_resp.status_code not in range(200, 300):
            error_message("Something went wrong when fetching resource translations...")
            return
        elif translations_resp.status_code == 404:
            translations = []
        else:
            translations = translations_resp.json()

        info_message(
            f"Cloning resource {existing_resource.get('id')} {existing_resource.get('name')} {existing_resource.get('path')}"
        )
        new_resource = self._clean_tax_element(existing_resource)
        new_resource.pop("id", None)
        created_resource_id = None
        if not self.dry_run:
            new_contentUri = self._clone_content_uri(new_resource["contentUri"])
            new_resource["contentUri"] = new_contentUri
            created_resource = self.tax_cli.create_node(new_resource)
            if created_resource.status_code not in range(200, 300):
                error_message(
                    f"Something went wrong when cloning '{existing_resource.get('id')}'. Got {created_resource.status_code} with body '{created_resource.text}'"
                )
                return

            created_resource_id = get_id_from_response(created_resource)
            update_translations(
                "nodes",
                created_resource_id,
                translations,
                self.tax_cli.update_translation,
            )

            connection["childId"] = created_resource_id
            self.tax_cli.create_node_connection(connection)
            self.tax_cli.update_metadata(
                "nodes", created_resource_id, existing_resource.get("metadata") or {}
            )

        if not self.dry_run:
            for resource_type in existing_resource.get("resourceTypes", []):
                self.tax_cli.connect_resource_resourcetype(
                    {
                        "resourceId": created_resource_id,
                        "resourceTypeId": resource_type.get("id"),
                    }
                )

    def _clone_content_uri(self, content_uri: str) -> str | None:
        try:
            _, content_type, content_id = content_uri.split(":")
        except ValueError:
            error_message(
                f"Could not understand content type and id of '{content_uri}'"
            )
            return None

        info_message(f"Cloning '{content_type}' with id '{content_id}'...")
        if content_type == "article":
            res = self.draft_cli.copy_article(content_id)
            if res.status_code not in range(200, 300):
                error_message(
                    f"Something went wrong when cloning '{content_uri}' got {res.status_code} with '{res.text}'"
                )
                return None
            new_id = res.json().get("id")
            new_uri = f"urn:article:{new_id}"

            milestone_message(f"Cloned article '{content_uri}' to '{new_uri}'...")
            return new_uri
        elif content_type == "learningpath":
            res = self.learningpath_cli.copy_with_current_title(int(content_id))
            if res.status_code not in range(200, 300):
                error_message(
                    f"Something went wrong when cloning '{content_uri}' got {res.status_code} with '{res.text}'"
                )
                return None
            new_id = res.json().get("id")
            new_uri = f"urn:learningpath:{new_id}"
            milestone_message(f"Cloned learningpath '{content_uri}' to '{new_uri}'...")
            return new_uri
        else:
            error_message(
                f"Can't clone content type of '{content_type}' for id '{content_id}'"
            )
            return None

    @staticmethod
    def _clean_tax_element(element: dict[Any, Any]) -> dict[Any, Any]:
        new_element = element.copy()
        new_element.pop("nodes", None)
        new_element.pop("resources", None)
        new_element.pop("url", None)
        new_element.pop("metadata", None)
        new_element.pop("contextId", None)
        new_element.pop("context", None)
        new_element.pop("contexts", None)
        new_element.pop("translations", None)
        new_element.pop("breadcrumbs", None)
        new_element.pop("path", None)
        new_element.pop("paths", None)
        new_element.pop("baseName", None)
        new_element.pop("rank", None)
        new_element.pop("primary", None)
        new_element.pop("parentId", None)
        new_element.pop("connectionId", None)
        new_element.pop("resourceTypes", None)
        return new_element

    @staticmethod
    def help() -> str:
        return "Clone a taxonomy subject"

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = CloneSubject.help()
        parser.add_argument("environment", help="Environment to clone subject in.")
        parser.add_argument("subject_urn", help="Taxonomy subject to clone.")
        parser.add_argument(
            "target_subject_urn",
            help="Taxonomy subject to clone into. May be omitted.",
            nargs="?",
        )
        parser.add_argument(
            "--dry-run",
            "-d",
            help="Dry run. Do not create elements in to_environment.",
            action="store_true",
        )
