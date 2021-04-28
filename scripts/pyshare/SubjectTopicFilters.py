from .ApiClients.TaxonomyClient import TaxonomyApiClient
from .migrating.MigrateCommand import MigrateCommand


class SubjectTopicFilters(MigrateCommand):

    def __init__(self, args):
        super().__init__(args)
        self.env = self.args.environment
        self.subject_urn = self.args.subject_urn
        self.source_filter_urn = self.args.source_filter_urn
        self.target_filter_urn = self.args.target_filter_urn
        self.cli = TaxonomyApiClient(self.env)

    def start(self):
        full_subject = self.cli.get_subject_tree(self.subject_urn)
        self._connect_topic_filters(full_subject.get("topics", []))

    def _connect_topic_filters(self, topics):

        if not topics:
            return

        for topic in topics:
            filter_ids = list(map(lambda x: x.get("id"), topic.get("filters", [])))
            topic_contains_source_filter = self.source_filter_urn in filter_ids
            topic_dont_have_target_filter = self.target_filter_urn not in filter_ids

            if topic_contains_source_filter and topic_dont_have_target_filter:
                relevance_id = self._get_relevance_id(topic.get("filters", []))
                self.cli.create_topic_filter({
                    "filterId": self.target_filter_urn,
                    "relevanceId": relevance_id,
                    "topicId": topic.get("id")
                })

            self._connect_topic_filters(topic.get("topics", []))
            self._connect_resource_filters(topic.get("resources", []))

    def _connect_resource_filters(self, resources):
        for resource in resources:
            filter_ids = list(map(lambda x: x.get("id"), resource.get("filters", [])))
            resource_contains_source_filter = self.source_filter_urn in filter_ids
            resource_dont_have_target_filter = self.target_filter_urn not in filter_ids

            if resource_contains_source_filter and resource_dont_have_target_filter:
                relevance_id = self._get_relevance_id(resource.get("filters", []))
                self.cli.create_resource_filter({
                    "filterId": self.target_filter_urn,
                    "relevanceId": relevance_id,
                    "resourceId": resource.get("id")
                })

    def _get_relevance_id(self, filters):
        f = list(filter(lambda x: x.get("id") == self.source_filter_urn, filters))
        return f[0].get("relevanceId") if f else "urn:relevance:core"

    @staticmethod
    def help():
        return "Connect subject-topics with given filter to a target-filter"

    @staticmethod
    def add_args(parser):
        parser.description = SubjectTopicFilters.help()
        parser.add_argument("environment", help="Environment to clone subject in.")
        parser.add_argument("subject_urn", help="Taxonomy subject.")
        parser.add_argument("source_filter_urn",
                            help="Connect subject-topics and resources with this filter-urn to target_filter.")
        parser.add_argument("target_filter_urn", help="Filter-urn to connect subject-topics and resources to.")
