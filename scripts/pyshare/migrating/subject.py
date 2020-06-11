from .MigrateCommand import MigrateCommand
from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..ndla_utils import env_folders, milestone_message, error_message


class MigrateSubject(MigrateCommand):
    from_env = None
    to_env = None
    dump_cli = None
    upload_cli = None
    dryRun = False
    subjectUrn = None

    def start(self):
        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment
        self.dump_cli = TaxonomyApiClient(self.from_env)
        self.upload_cli = TaxonomyApiClient(self.to_env)
        self.subjectUrn = self.args.subjectUrn
        self.dryRun = self.args.dryRun
        self.migrate_subject()

    def migrate_subject(self):
        if self.subjectUrn is None:
            print("Wat")
            return

        #subject = self.dump_cli.get_subject(self.subjectUrn)
        #filters = self.dump_cli.get_subject_filters(self.subjectUrn)
        #topics = self.dump_cli.get_subject_topics(self.subjectUrn)
        #resources = self.dump_cli.get_subject_resources(self.subjectUrn)
        taxonomy = self.dump_cli.get_subject_tree(self.subjectUrn)

        subject = self.upload_cli.get_subject(self.subjectUrn)
        if subject is None:
            print("Do not import new subject")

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
            connect_function = self.upload_cli.create_subject_topic
        else:
            get_connection_function = self.dump_cli.get_topic_subtopic
            connect_function = self.upload_cli.create_topic_subtopic

        topic_exists = self.upload_cli.get_topic(topic.get("id"))
        if topic_exists.status_code == 404:
            print("create new topic")
            new_topic = self._clean_tax_element(topic)
            subject_connection = get_connection_function(topic.get("connectionId")).json()
            if not self.dryRun:
                # TODO: replace article-id based on file.
                self.upload_cli.create_topic(new_topic)
                connect_function(subject_connection)
                # TODO: connect filters?
            else:
                print("creating topic {}".format(topic))
                print("creating subject-topic {}",format(subject_connection))
        else:
            # TODO: Topic exists. Check subtopics
            # TODO: Check if all resources exists


    @staticmethod
    def _clean_tax_element(element: dict):
        new_element = element.copy()
        # TODO: Check if all theese are neccesary
        del new_element["connectionId"]
        del new_element["topics"]
        del new_element["resources"]
        del new_element["parent"]
        del new_element["path"]
        del new_element["paths"]
        del new_element["filters"]
        del new_element["rank"]
        del new_element["isPrimary"]
        return new_element

    @staticmethod
    def help():
        return "Migrate taxonomy subject between environments"

    @staticmethod
    def add_args(parser):
        parser.description = MigrateSubject.help()
        parser.add_argument("from_environment", nargs='?',
                            help="Environment to get versions of components to deploy. Skip this or use 'latest' to deploy latest version to to_environment.")
        parser.add_argument("to_environment", help="Environment to deploy components in.")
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