import json
import os

from .MigrateCommand import MigrateCommand
from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..ndla_utils import env_folders, warning_message, error_message


class MigrateSubject(MigrateCommand):
    from_env = None
    to_env = None
    dump_cli = None
    upload_cli = None
    dryRun = False
    subjectUrn = None
    mapping = {}

    def start(self):
        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment
        self.dump_cli = TaxonomyApiClient(self.from_env)
        self.upload_cli = TaxonomyApiClient(self.to_env)
        self.subjectUrn = self.args.subjectUrn
        self.dryRun = self.args.dryRun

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
        if self.subjectUrn is None:
            print("Wat")
            return

        # subject = self.dump_cli.get_subject(self.subjectUrn)
        # filters = self.dump_cli.get_subject_filters(self.subjectUrn)
        # topics = self.dump_cli.get_subject_topics(self.subjectUrn)
        # resources = self.dump_cli.get_subject_resources(self.subjectUrn)
        taxonomy = self.dump_cli.get_subject_tree(self.subjectUrn)

        subject = self.upload_cli.get_subject(self.subjectUrn)
        if subject.status_code == 404:
            print("create subject")
            new_subject = {
                "id": self.subjectUrn,
                "name": "Midlertidig navn"
            }
            if not self.dryRun:
                self.upload_cli.create_subject(new_subject)

        # create filters in new environment
        for old_filter in taxonomy.get("filters", []):
            filter_exists = self.upload_cli.get_filter(old_filter.get("id"))
            if filter_exists.status_code == 404:
                old_filter["subjectId"] = self.subjectUrn
                if not self.dryRun:
                    self.upload_cli.create_filter(old_filter)
                else:
                    print("creating filter: {}".format(old_filter))

        # recursive create topic and resources
        for root_topic in taxonomy.get("topics"):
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
            print("create new topic")
            new_topic = self._clean_tax_element(topic)
            subject_connection = get_connection_function(topic.get("connectionId")).json()
            if not self.dryRun:
                new_topic["contentUri"] = self._convert_content_uri(new_topic.get("contentUri"))
                self.upload_cli.create_topic(new_topic)
                connect_function(subject_connection)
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
            else:
                print("creating topic {}".format(topic))
                print("creating subject-topic {}", format(subject_connection))
                print("connecting filters {}".format(topic.get("filters")))
        else:
            print("update topic")
            # TODO: Topic exists. Check subtopics
            # TODO: Check if all resources exists
            existing_topic = topic_exists.json()
            if not self.dryRun:
                existing_topic["contentUri"] = self._convert_content_uri(existing_topic.get("contentUri"))
                self.upload_cli.update_topic(existing_topic.get("id"), existing_topic)
            else:
                print("updating topic {}".format(existing_topic))

            for topics in topic.get("topics", []):
                self._migrate_topic(topics, False)
            for resources in topic.get("resources", []):
                self._migrate_resource(resources)

    def _migrate_resource(self, resource: dict):
        resource_exists = self.upload_cli.get_resource(resource.get("id"))
        if resource_exists.status_code == 404:
            print("create new resource")
            new_resource = self._clean_tax_element(resource)
            topic_connection = self.dump_cli.get_topic_resource(resource.get("connectionId")).json()
            if not self.dryRun:
                new_resource["contentUri"] = self._convert_content_uri(new_resource.get("contentUri"))
                self.upload_cli.create_resource(new_resource)
                self.upload_cli.connect_topic_resource(topic_connection)
                for resource_type in resource.get("resourceTypes"):
                    self.upload_cli.connect_resource_resourcetype({
                        "resourceId": new_resource.get("id"),
                        "resourceTypeId": resource_type.get("id")
                    })
                for resource_filter in resource.get("filters"):
                    self.upload_cli.create_topic_filter({
                        "filterId": resource_filter.get("id"),
                        "relevanceId": resource_filter.get("relevanceId"),
                        "resourceId": resource.get("id")
                    })
        else:
            print("update resource")
            existing_resource = resource_exists.json()
            if not self.dryRun:
                print(existing_resource)
                existing_resource["contentUri"] = self._convert_content_uri(resource.get("contentUri"))
                self.upload_cli.update_resource(existing_resource.get("id"), existing_resource)
                topic_connection = self.dump_cli.get_topic_resource(existing_resource.get("connectionId")).json()
                if topic_connection is not None:
                    self.upload_cli.connect_topic_resource(topic_connection)
                for resource_type in resource.get("resourceTypes"):
                    self.upload_cli.connect_resource_resourcetype({
                        "resourceId": existing_resource.get("id"),
                        "resourceTypeId": resource_type.get("id")
                    })
            else:
                print("update resource {}".format(existing_resource))

    def _convert_content_uri(self, content_uri):
        if content_uri is not None:
            article_id = int(content_uri.replace("urn:article:", ""))
            article_mapping = self.mapping.get(article_id, {})
            if article_mapping.get("error"):
                return content_uri
            new_id = article_mapping.get("to_id")
            if new_id is not None:
                return f"urn:article:{new_id}"
        return content_uri

    @staticmethod
    def _clean_tax_element(element: dict):
        new_element = element.copy()
        # del new_element["connectionId"]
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
        parser.add_argument("from_environment", nargs='?',
                            help="Environment to get versions of components to deploy. " +
                                 "Skip this or use 'latest' to deploy latest version to to_environment.")
        parser.add_argument("to_environment", help="Environment to deploy components in.")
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
        parser.add_argument("--subjectUrn", "-s", help="taxonomy subject to migrate.")
        parser.add_argument("--dryRun",
                            "-d",
                            help="Dry run. Do not create elements in to_environment.", action="store_true")

    @staticmethod
    def completion():
        return (
            env_folders(),
            env_folders()
        )
