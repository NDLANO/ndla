import json
import os

from requests import Response

from .MigrateCommand import MigrateCommand
from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..ApiClients.DraftApiClient import DraftApiClient
from ..ApiClients.LearningpathInternApiClient import LearningpathApiClient
from ..ndla_utils import env_folders, info_message, warning_message, error_message, fail_with_message
from typing import Callable


class CloneSubject(MigrateCommand):
    env = None
    tax_cli = None
    draft_cli = None
    learningpath_cli = None
    dry_run = False
    subject_urn = None

    def start(self):
        self.env = self.args.environment
        self.tax_cli = TaxonomyApiClient(self.env)
        self.draft_cli = DraftApiClient(self.env)
        self.learningpath_cli = LearningpathApiClient(self.env)
        self.subject_urn = self.args.subject_urn
        self.dry_run = self.args.dry_run

        self.clone_subject()

    def update_translations(self, urn: str, translations: list, update_trans_func: Callable[[str, str, str], Response]):
        for translation in translations:
            if all(k in translation for k in ['name', 'language']):
                update_trans_func(urn, translation['language'], translation['name'])
            else:
                warning_message(f"Found invalid translation: '{translation}' when updating new subject.")

    def clone_subject(self):
        existing_subject = self.tax_cli.get_subject_tree(self.subject_urn)
        new_subject_id = None

        info_message(f"Creating new subject {existing_subject.get('name')}")
        if not self.dry_run:
            new_subject_response = self.tax_cli.create_subject({
                "name": existing_subject.get("name")
            })

            if new_subject_response.status_code not in range(200, 300):
                error_message("Something went wrong when creating cloned subject...")
                return

            new_subject_path = new_subject_response.headers.get('Location')
            new_subject_id = new_subject_path.split('/')[-1]

            if not new_subject_id:
                warning_message("Could not get id of cloned subject")
                return

            self.tax_cli.update_subject_metadata(new_subject_id, existing_subject.get("metadata"))
            translations_resp = self.tax_cli.get_subject_translations(self.subject_urn)

            if translations_resp.status_code not in range(200, 300):
                error_message("Something went wrong when fetching subject translations...")
                return

            self.update_translations(new_subject_id, translations_resp.json(), self.tax_cli.put_subject_translation)

        self._clone_filters(existing_subject.get('filters', []), new_subject_id)

        # recursive create/update topic and resources
        for root_topic in existing_subject.get("topics"):
            self._clone_topic(root_topic, True, new_subject_id)

    def _clone_filters(self, existing_filters, new_subject_id):
        for old_filter in existing_filters:
            info_message(f"creating filter: {old_filter.get('name')}")
            if not self.dry_run:
                old_filter["subjectId"] = new_subject_id
                old_filter.pop("id", None)  # Remove id field from filter dict if it exists to create a clone
                self.tax_cli.create_filter(old_filter)

    def _clone_topic(self, existing_topic: dict, is_root: bool, parent_subject_id: str, parent_topic_id: str = None):
        if is_root:
            get_connection_function = self.tax_cli.get_subject_topic
            connect_function = self.tax_cli.connect_subject_topic
        else:
            get_connection_function = self.tax_cli.get_topic_subtopic
            connect_function = self.tax_cli.connect_topic_subtopic

        info_message(
            f"Cloning topic {existing_topic.get('id')} {existing_topic.get('name')} {existing_topic.get('path')}")
        new_topic = self._clean_tax_element(existing_topic)
        new_topic.pop('id', None)  # Remove id field if it exists to create a clone
        created_topic_id = None

        translations = self.tax_cli.get_resource_translations(existing_topic.get('id'))

        connection = get_connection_function(existing_topic.get("connectionId")).json()
        connection.pop('id', None)
        connection.pop('subjectid', None)
        connection.pop('topicid', None)

        if not self.dry_run:
            new_topic["contentUri"] = self._clone_content_uri(new_topic.get("contentUri"))
            created_topic = self.tax_cli.create_topic(new_topic)

            created_topic_id = created_topic.headers.get('Location').split('/')[-1]

            self.update_translations(created_topic_id, translations.json(), self.tax_cli.put_topic_translation)

            if is_root:
                connection['subjectid'] = parent_subject_id
                connection['topicid'] = created_topic_id
            else:
                connection['topicid'] = parent_topic_id
                connection['subtopicid'] = created_topic_id

            connect_function(connection)
            self.tax_cli.update_topic_metadata(created_topic_id, existing_topic.get("metadata"))

        # connect filters to topic
        if not self.dry_run:
            for topic_filter in existing_topic.get("filters", []):
                topic_filter['subjectid'] = parent_subject_id
                topic_filter.pop('id', None)

                new_topic_filter = self.tax_cli.create_filter(topic_filter)
                new_topic_filter_id = new_topic_filter.headers.get('Location').split('/')[-1]
                # connect filters to new topic
                self.tax_cli.create_topic_filter({
                    "filterId": new_topic_filter_id,
                    "relevanceId": topic_filter.get("relevanceId"),
                    "topicId": created_topic_id
                })
        # Migrate subtopics
        for topics in existing_topic.get("topics", []):
            self._clone_topic(topics, False, parent_subject_id, created_topic_id)
        # Migrate resources
        for resources in existing_topic.get("resources", []):
            self._clone_resource(resources, parent_subject_id, created_topic_id)

    def _clone_resource(self, existing_resource: dict, parent_subject_id: str, parent_topic_id: str):
        topic_connection = self.tax_cli.get_topic_resource(existing_resource.get("connectionId")).json()
        topic_connection['topicid'] = parent_topic_id

        translations = self.tax_cli.get_resource_translations(existing_resource.get('id'))
        info_message(
            f"Cloning resource {existing_resource.get('id')} {existing_resource.get('name')} {existing_resource.get('path')}")
        new_resource = self._clean_tax_element(existing_resource)
        new_resource.pop('id', None)
        created_resource_id = None
        if not self.dry_run:
            new_resource["contentUri"] = self._clone_content_uri(new_resource.get("contentUri"))
            created_resource = self.tax_cli.create_resource(new_resource)
            created_resource_id = created_resource.headers.get('Location').split('/')[-1]

            self.update_translations(created_resource_id, translations.json(), self.tax_cli.put_resource_translation)

            topic_connection['resourceid'] = created_resource_id
            self.tax_cli.connect_topic_resource(topic_connection)
            self.tax_cli.update_resource_metadata(created_resource_id, existing_resource.get("metadata"))

        if not self.dry_run:
            for resource_type in existing_resource.get("resourceTypes"):
                self.tax_cli.connect_resource_resourcetype({
                    "resourceId": created_resource_id,
                    "resourceTypeId": resource_type.get("id")
                })
        if not self.dry_run:
            for resource_filter in existing_resource.get("filters"):
                resource_filter['subjectid'] = parent_subject_id
                resource_filter.pop('id', None)

                new_filter = self.tax_cli.create_filter(resource_filter)
                new_filter_id = new_filter.headers.get('Location').split('/')[-1]

                self.tax_cli.create_resource_filter({
                    "filterId": new_filter_id,
                    "relevanceId": resource_filter.get("relevanceId"),
                    "resourceId": created_resource_id
                })

    def _clone_content_uri(self, content_uri: str):
        try:
            _, content_type, content_id = content_uri.split(':')
        except ValueError:
            error_message(f"Could not understand content type and id of '{content_uri}'")
            return None

        info_message(f"Cloning '{content_type}' with id '{content_id}'...")
        if content_type == 'article':
            res = self.draft_cli.copy_article(content_id)
            if res.status_code not in range(200, 300):
                error_message(
                    f"Something went wrong when cloning '{content_uri}' got {res.status_code} with '{res.text}'")
            new_id = res.json().get('id')

            return f"urn:article:{new_id}"
        elif content_type == 'learningpath':
            res = self.learningpath_cli.copy_with_current_title(content_id)
            if res.status_code not in range(200, 300):
                error_message(
                    f"Something went wrong when cloning '{content_uri}' got {res.status_code} with '{res.text}'")
            new_id = res.json().get('id')
            return f"urn:learningpath:{new_id}"
        else:
            error_message(f"Can't clone content type of '{content_type}' for id '{content_id}'")
            return None

    @staticmethod
    def _clean_tax_element(element: dict):
        new_element = element.copy()
        new_element.pop('topics', None)
        new_element.pop('resources', None)
        new_element.pop('filters', None)
        return new_element

    @staticmethod
    def help():
        return "Clone a taxonomy subject"

    @staticmethod
    def add_args(parser):
        parser.description = CloneSubject.help()
        parser.add_argument("environment", help="Environment to clone subject in.")
        parser.add_argument("subject_urn", help="Taxonomy subject to clone..")
        parser.add_argument("--dry-run", "-d", help="Dry run. Do not create elements in to_environment.",
                            action="store_true")

    @staticmethod
    def completion():
        return (
            env_folders(),
            []
        )
