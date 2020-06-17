import json
import os

from .MigrateCommand import MigrateCommand
from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..ndla_utils import env_folders, info_message, warning_message, error_message


class MigrateSubject(MigrateCommand):
    from_env = None
    to_env = None
    dump_cli = None
    upload_cli = None
    dry_run = False
    subject_urn = None
    mapping = {}

    def start(self):
        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment
        self.dump_cli = TaxonomyApiClient(self.from_env)
        self.upload_cli = TaxonomyApiClient(self.to_env)
        self.subject_urn = self.args.subject_urn
        self.dry_run = self.args.dry_run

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

                if mapping_obj.get('from_env') != self.from_env:
                    warning_message(
                        f"From environment specified '{self.from_env}' " +
                        f"does not equal from environment from file '{mapping_obj.get('from_env')}'.")

                if mapping_obj.get('to_env') != self.to_env:
                    warning_message(
                        f"To environment specified '{self.to_env}' " +
                        f"does not equal to environment from file '{mapping_obj.get('to_env')}'.")

            self.mapping = {
                article['from_id']: {
                    'to_id': article.get('to_id'),
                    'error': article.get('error')
                }
                for article in mapping_obj['results']
            }

        self.migrate_subject()

    def migrate_subject(self):
        if self.subject_urn is None:
            error_message("You have forgot the subject urn. Shame!")
            return

        subject = self.dump_cli.get_subject_tree(self.subject_urn)

        existing_subject = self.upload_cli.get_subject(self.subject_urn)
        if existing_subject.status_code == 404:
            info_message(f"Creating new subject {subject.get('name')}")
            if not self.dry_run:
                self.upload_cli.create_subject({
                    "id": self.subject_urn,
                    "name": subject.get("name")
                })
                self.upload_cli.update_subject_metadata(subject.get("id"), subject.get("metadata"))
        else:
            info_message(f"Updating subject {subject.get('name')}")
            if not self.dry_run:
                self.upload_cli.update_subject_metadata(subject.get("id"), subject.get("metadata"))

        # create filters in new environment
        for old_filter in subject.get("filters", []):
            filter_exists = self.upload_cli.get_filter(old_filter.get("id"))
            if filter_exists.status_code == 404:
                info_message(f"creating filter: {old_filter.get('name')}")
                old_filter["subjectId"] = self.subject_urn
                if not self.dry_run:
                    self.upload_cli.create_filter(old_filter)

        # recursive create/update topic and resources
        for root_topic in subject.get("topics"):
            self._migrate_topic(root_topic, True)

    def _migrate_topic(self, topic: dict, is_root: bool):
        if is_root:
            get_connection_function = self.dump_cli.get_subject_topic
            connect_function = self.upload_cli.connect_subject_topic
        else:
            get_connection_function = self.dump_cli.get_topic_subtopic
            connect_function = self.upload_cli.connect_topic_subtopic

        topic_exists = self.upload_cli.get_topic(topic.get("id"))
        if topic_exists.status_code == 404:
            info_message(f"creating topic {topic.get('id')} {topic.get('name')} {topic.get('path')}")
            new_topic = self._clean_tax_element(topic)
            subject_connection = get_connection_function(topic.get("connectionId")).json()
            if not self.dry_run:
                new_topic["contentUri"] = self._convert_content_uri(new_topic.get("contentUri"))
                self.upload_cli.create_topic(new_topic)
                connect_function(subject_connection)
                self.upload_cli.update_topic_metadata(topic.get("id"), topic.get("metadata"))
        else:
            info_message(f"updating topic {topic.get('id')} {topic.get('name')} {topic.get('path')}")
            existing_topic = topic_exists.json()
            if not self.dry_run:
                existing_topic["contentUri"] = self._convert_content_uri(existing_topic.get("contentUri"))
                self.upload_cli.update_topic(existing_topic.get("id"), existing_topic)
                self.upload_cli.update_topic_metadata(existing_topic.get("id"), existing_topic.get("metadata"))

        # connect filters to topic
        if not self.dry_run:
            for topic_filter in topic.get("filters", []):
                # connect filters to new topic
                self.upload_cli.create_topic_filter({
                    "filterId": topic_filter.get("id"),
                    "relevanceId": topic_filter.get("relevanceId"),
                    "topicId": topic.get("id")
                })
        # Migrate subtopics
        for topics in topic.get("topics", []):
            self._migrate_topic(topics, False)
        # Migrate resources
        for resources in topic.get("resources", []):
            self._migrate_resource(resources)

    def _migrate_resource(self, resource: dict):
        resource_exists = self.upload_cli.get_resource(resource.get("id"))
        topic_connection = self.dump_cli.get_topic_resource(resource.get("connectionId")).json()
        if resource_exists.status_code == 404:
            info_message(f"creating resource {resource.get('id')} {resource.get('name')} {resource.get('path')}")
            new_resource = self._clean_tax_element(resource)
            if not self.dry_run:
                new_resource["contentUri"] = self._convert_content_uri(new_resource.get("contentUri"))
                self.upload_cli.create_resource(new_resource)
                self.upload_cli.connect_topic_resource(topic_connection)
                self.upload_cli.update_resource_metadata(resource.get("id"), resource.get("metadata"))
        else:
            info_message(f"updating resource {resource.get('id')} {resource.get('name')} {resource.get('path')}")
            existing_resource = resource_exists.json()
            if not self.dry_run:
                existing_resource["contentUri"] = self._convert_content_uri(resource.get("contentUri"))
                self.upload_cli.update_resource(existing_resource.get("id"), existing_resource)
                self.upload_cli.connect_topic_resource(topic_connection)
                self.upload_cli.update_resource_metadata(existing_resource.get("id"), existing_resource.get("metadata"))

        if not self.dry_run:
            for resource_type in resource.get("resourceTypes"):
                self.upload_cli.connect_resource_resourcetype({
                    "resourceId": resource.get("id"),
                    "resourceTypeId": resource_type.get("id")
                })
        if not self.dry_run:
            for resource_filter in resource.get("filters"):
                self.upload_cli.create_resource_filter({
                    "filterId": resource_filter.get("id"),
                    "relevanceId": resource_filter.get("relevanceId"),
                    "resourceId": resource.get("id")
                })

    def _convert_content_uri(self, content_uri):
        if content_uri is not None and "urn:article:" in content_uri:
            article_id = int(content_uri.replace("urn:article:", ""))
            article_mapping = self.mapping.get(article_id, {})
            if article_mapping.get("error"):
                return content_uri
            new_id = article_mapping.get("to_id")
            if new_id is not None:
                info_message(f"changing contentUri from  urn:article:{article_id} to urn:article:{new_id}")
                return f"urn:article:{new_id}"
        return content_uri

    @staticmethod
    def _clean_tax_element(element: dict):
        new_element = element.copy()
        if new_element.get("topics") is not None:
            del new_element["topics"]
        if new_element.get("resources") is not None:
            del new_element["resources"]
        if new_element.get("filters") is not None:
            del new_element["filters"]
        return new_element

    @staticmethod
    def help():
        return "Migrate taxonomy subject between environments"

    @staticmethod
    def add_args(parser):
        parser.description = MigrateSubject.help()
        parser.add_argument("from_environment", help="Environment to get subject from.")
        parser.add_argument("to_environment", help="Environment to update subject in.")
        parser.add_argument(
            "mapping_file",
            help="Path to mapping file that includes mapping from old id to new id to use for contentUri.",
            nargs='?'
        )
        parser.add_argument(
            "--without-mapping-file",
            "-w",
            help="Skips converting contentUri by not supplying the mapping file.", action="store_true"
        )
        parser.add_argument("--subject-urn", "-s", help="taxonomy subject to migrate.")
        parser.add_argument("--dry-run",
                            "-d",
                            help="Dry run. Do not create elements in to_environment.", action="store_true")

    @staticmethod
    def completion():
        return (
            env_folders(),
            env_folders()
        )
