from requests import Response

from .MigrateCommand import MigrateCommand
from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..ApiClients.DraftApiClient import DraftApiClient
from ..ApiClients.LearningpathInternApiClient import LearningpathApiClient
from ..ndla_utils import env_folders, info_message, warning_message, error_message, fail_with_message, milestone_message
from typing import Callable, Union


def get_id_from_response(response: Response) -> Union[None, str]:
    def error():
        warning_message(
            f"Could not get new id from response with code {response.status_code} and '{response.text}'")
        return None

    path = response.headers.get('Location')
    if not path:
        return error()
    split = path.split('/')
    if len(split) < 1:
        return error()

    return split[-1]


def update_translations(urn: str, translations: list, update_trans_func: Callable[[str, str, str], Response]):
    for translation in translations:
        if all(k in translation for k in ['name', 'language']):
            res = update_trans_func(urn, translation['language'], translation['name'])
            if res.status_code in range(200, 300):
                milestone_message(f"\tSuccessfully updated translation '{translation['language']}' for '{urn}")
        else:
            warning_message(f"Found invalid translation: '{translation}' when updating '{urn}'.")


class CloneSubject(MigrateCommand):
    env = None
    tax_cli = None
    draft_cli = None
    learningpath_cli = None
    dry_run = False
    subject_urn = None
    target_subject_urn = None
    filter_mapping = None

    def start(self):
        self.env = self.args.environment
        self.tax_cli = TaxonomyApiClient(self.env)
        self.draft_cli = DraftApiClient(self.env)
        self.learningpath_cli = LearningpathApiClient(self.env)
        self.subject_urn = self.args.subject_urn
        self.target_subject_urn = self.args.target_subject_urn
        self.dry_run = self.args.dry_run

        self.clone_subject()

    def create_new_subject(self, name):
        new_subject_response = self.tax_cli.create_subject({
            "name": name
        })

        if new_subject_response.status_code not in range(200, 300):
            error_message("Something went wrong when creating cloned subject...")
            return

        return get_id_from_response(new_subject_response)

    def clone_subject(self):
        existing_subject = self.tax_cli.get_subject_tree(self.subject_urn)
        new_subject_id = self.target_subject_urn

        info_message(f"Creating new subject {existing_subject.get('name')}")
        if not self.dry_run:
            if not new_subject_id:
                new_subject_id = self.create_new_subject(existing_subject.get('name'))
            else:
                target_sub = self.tax_cli.get_subject(new_subject_id)
                if target_sub.status_code not in range(200, 300):
                    error_message(f"Target subject urn '{new_subject_id}' got {target_sub.status_code} with body '{target_sub.text}' when fetching")
                    return

            if not new_subject_id:
                warning_message("Could not get id of cloned subject")
                return
            else:
                milestone_message(f"\tCreated clone of '{self.subject_urn}' with new id '{new_subject_id}'")

            self.tax_cli.update_subject_metadata(new_subject_id, existing_subject.get("metadata"))

            translations_resp = self.tax_cli.get_subject_translations(self.subject_urn)
            if translations_resp.status_code not in range(200, 300):
                error_message("Something went wrong when fetching subject translations...")
                return
            elif translations_resp.status_code == 404:
                translations = []
            else:
                translations = translations_resp.json()

            update_translations(new_subject_id, translations, self.tax_cli.put_subject_translation)

        self.filter_mapping = self._clone_filters(existing_subject.get('filters', []), new_subject_id)

        # recursive create/update topic and resources
        for root_topic in existing_subject.get("topics"):
            self._clone_topic(root_topic, True, new_subject_id, None)

    def _clone_filters(self, existing_filters, new_subject_id):
        filter_mapping = {}
        for old_filter in existing_filters:
            info_message(f"Cloning filter: {old_filter.get('name')}")
            if not self.dry_run:
                old_filter["subjectId"] = new_subject_id
                old_id = old_filter.pop("id", None)
                resp = self.tax_cli.create_filter(old_filter)
                if resp.status_code not in range(200, 300):
                    error_message(f"Something went wrong when cloning '{old_id}'")
                new_filter_id = get_id_from_response(resp)
                filter_mapping[old_id] = new_filter_id
        return filter_mapping

    def _clone_topic(
            self,
            existing_topic: dict,
            is_root: bool,
            parent_subject_id: str,
            parent_topic_id: Union[str, None]
    ):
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

        translations_resp = self.tax_cli.get_topic_translations(existing_topic.get('id'))
        if translations_resp.status_code not in range(200, 300):
            error_message("Something went wrong when fetching topic translations...")
            return
        elif translations_resp.status_code == 404:
            translations = []
        else:
            translations = translations_resp.json()

        connection = get_connection_function(existing_topic.get("connectionId")).json()
        connection.pop('id', None)
        connection.pop('subjectid', None)
        connection.pop('topicid', None)

        if not self.dry_run:
            new_topic["contentUri"] = self._clone_content_uri(new_topic.get("contentUri"))
            created_topic = self.tax_cli.create_topic(new_topic)

            created_topic_id = get_id_from_response(created_topic)

            update_translations(created_topic_id, translations, self.tax_cli.put_topic_translation)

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
                new_filter_id = self.filter_mapping.get(topic_filter['id'], topic_filter['id'])
                res = self.tax_cli.create_topic_filter({
                    "filterId": new_filter_id,
                    "relevanceId": topic_filter.get("relevanceId"),
                    "topicId": created_topic_id
                })

                if res.status_code in range(200, 300):
                    milestone_message(
                        f"Successfully created topic filter connection {created_topic_id} -> {new_filter_id}")

        # Migrate subtopics
        for topics in existing_topic.get("topics", []):
            self._clone_topic(topics, False, parent_subject_id, created_topic_id)
        # Migrate resources
        for resources in existing_topic.get("resources", []):
            self._clone_resource(resources, parent_subject_id, created_topic_id)

    def _clone_resource(self, existing_resource: dict, parent_subject_id: str, parent_topic_id: str):
        topic_connection = self.tax_cli.get_topic_resource(existing_resource.get("connectionId")).json()
        topic_connection['topicid'] = parent_topic_id

        translations_resp = self.tax_cli.get_resource_translations(existing_resource.get('id'))
        if translations_resp.status_code not in range(200, 300):
            error_message("Something went wrong when fetching resource translations...")
            return
        elif translations_resp.status_code == 404:
            translations = []
        else:
            translations = translations_resp.json()

        info_message(
            f"Cloning resource {existing_resource.get('id')} {existing_resource.get('name')} {existing_resource.get('path')}")
        new_resource = self._clean_tax_element(existing_resource)
        new_resource.pop('id', None)
        created_resource_id = None
        if not self.dry_run:
            new_resource["contentUri"] = self._clone_content_uri(new_resource.get("contentUri"))
            created_resource = self.tax_cli.create_resource(new_resource)
            if created_resource.status_code not in range(200, 300):
                error_message(f"Something went wrong when cloning '{existing_resource.get('id')}'")
                return

            created_resource_id = get_id_from_response(created_resource)
            update_translations(created_resource_id, translations, self.tax_cli.put_resource_translation)

            topic_connection['resourceId'] = created_resource_id
            self.tax_cli.connect_topic_resource(topic_connection)
            self.tax_cli.update_resource_metadata(created_resource_id, existing_resource.get("metadata"))

        if not self.dry_run:
            for resource_type in existing_resource.get("resourceTypes"):
                self.tax_cli.connect_resource_resourcetype({
                    "resourceId": created_resource_id,
                    "resourceTypeId": resource_type.get("id")
                })

        # connect filters to resource
        if not self.dry_run:
            for resource_filter in existing_resource.get("filters", []):
                new_filter_id = self.filter_mapping.get(resource_filter['id'], resource_filter['id'])
                res = self.tax_cli.create_resource_filter({
                    "filterId": new_filter_id,
                    "relevanceId": resource_filter.get("relevanceId"),
                    "resourceId": created_resource_id
                })

                if res.status_code in range(200, 300):
                    milestone_message(
                        f"Successfully created resource filter connection {created_resource_id} -> {new_filter_id}")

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
                return None
            new_id = res.json().get('id')
            new_uri = f"urn:article:{new_id}"

            milestone_message(f"Cloned article '{content_uri}' to '{new_uri}'...")
            return new_uri
        elif content_type == 'learningpath':
            res = self.learningpath_cli.copy_with_current_title(content_id)
            if res.status_code not in range(200, 300):
                error_message(
                    f"Something went wrong when cloning '{content_uri}' got {res.status_code} with '{res.text}'")
                return None
            new_id = res.json().get('id')
            new_uri = f"urn:learningpath:{new_id}"
            milestone_message(f"Cloned learningpath '{content_uri}' to '{new_uri}'...")
            return new_uri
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
        parser.add_argument("subject_urn", help="Taxonomy subject to clone.")
        parser.add_argument("target_subject_urn", help="Taxonomy subject to clone into. May be omitted.", nargs='?')
        parser.add_argument("--dry-run", "-d", help="Dry run. Do not create elements in to_environment.",
                            action="store_true")

    @staticmethod
    def completion():
        return (
            env_folders(),
            []
        )
