from .ApiClients.TaxonomyClient import TaxonomyApiClient
from .migrating.MigrateCommand import MigrateCommand


class SubjectTopicFilters(MigrateCommand):

    def __init__(self, args):
        super().__init__(args)
        self.env = self.args.environment
        self.subject_urn = self.args.subject_urn
        self.source_filter_urn = self.args.source_filter_urn
        self.target_filter_urn = self.args.target_filter_urn  # urn:filter:bf4ca63f-c67f-40be-b1ea-a8963315c2df
        self.cli = TaxonomyApiClient(self.env)

    def start(self):
        full_subject = self.cli.get_subject_tree(self.subject_urn)

        self._connect_topic_filters(full_subject.get("topics", []))
        self._connect_resource_filters(full_subject.get("resources", []))

    def _connect_topic_filters(self, topics):
        for topic in topics:
            filter_ids = list(map(lambda x: x.get("id"), topic.get("filters", [])))
            does_topic_contain_target_filter = self.target_filter_urn in filter_ids

            if not does_topic_contain_target_filter:
                relevance_id = self._get_relevance_id(topic.get("filters", []))
                self.cli.create_topic_filter({
                    "filterId": self.target_filter_urn,
                    "relevanceId": relevance_id,
                    "topicId": topic.get("id")
                })

    def _connect_resource_filters(self, resources):
        for resource in resources:
            filter_ids = list(map(lambda x: x.get("id"), resource.get("filters", [])))
            does_resource_contain_target_filter = self.target_filter_urn in filter_ids

            if not does_resource_contain_target_filter:
                relevance_id = self._get_relevance_id(resource.get("filters", []))
                self.cli.create_resource_filter({
                    "filterId": self.target_filter_urn,
                    "relevanceId": relevance_id,
                    "resourceId": resource.get("id")
                })

    def _get_relevance_id(self, filters):
        f = list(filter(lambda x: x.get("id") == self.target_filter_urn, filters))
        return f[0].get("relevanceId") if f else "urn:relevance:core"

    @staticmethod
    def help():
        return "Connect subject-topics with given filter to a target-filter"

    @staticmethod
    def add_args(parser):
        parser.description = SubjectTopicFilters.help()
        parser.add_argument("environment", help="Environment to clone subject in.")
        parser.add_argument("subject_urn", help="Taxonomy subject.")
        parser.add_argument("source_filter_urn", help="Connect subject-topics and resources with this filter-urn to target_filter.")
        parser.add_argument("target_filter_urn", help="Filter-urn to connect subject-topics and resources to.")
