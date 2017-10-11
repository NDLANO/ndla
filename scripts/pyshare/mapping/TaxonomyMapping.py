from json import dumps, loads
from fabric.contrib.console import confirm
from ..ApiClients import TaxonomyApiClient, ArticleApiInternClient, LearningpathInternApiClient
from ..ndla_utils import warning_message, milestone_message, info_message

class TaxonomyMapping:
    def __init__(self, settings):
        self.__cli = TaxonomyApiClient(settings["env"])
        self.__article_cli = ArticleApiInternClient(settings["env"])
        self.__learningpath_cli = LearningpathInternApiClient(settings["env"])
        self.force_overwrite_content_uri = settings["force-overwrite"]

    def __get_article_id(self, external_id):
        ret = self.__article_cli.get_new_id_from_old(external_id)
        if ret.status_code == 200:
            return ret.json()

        try:
            import_resp = self.__article_cli.import_node(external_id)
            if import_resp.status_code == 200:
                return self.__article_cli.get_article_id_from_import_status(external_id, import_resp.json())
        except:
            pass

        return None

    def __get_learningpath_id(self, external_id):
        return self.__learningpath_cli.get_new_id_from_old(external_id)

    def __get_api_id(self, type_id, resource_id):
        if type_id == "learning-path":
            return self.__get_learningpath_id(resource_id)
        else:
            return self.__get_article_id(resource_id)

    class ResourceUrn:
        def __init__(self, urn):
            self.__urn = urn

        def __str__(self):
            return self.urn

        @property
        def urn(self):
            return self.__urn

        @property
        def id(self):
            return self.__urn.split(":")[-1]

    def __update_resources(self):
        info_message("Updating taxonomy mapping for resources")

        resource_types = self.__cli.get_resource_resourcetypes()
        for resource_type in resource_types:
            type_id = resource_type["resourceTypeId"].split(":")[-1]
            resource_id = resource_type["resourceId"]
            resource = self.__cli.get_resource(resource_id)

            self.__update_mapping(type_id, self.ResourceUrn(resource_id), resource, self.__cli.update_resource)

    def __update_topics(self):
        info_message("Updating taxonomy mapping for topics")

        topics = self.__cli.get_topics()
        for topic in topics:
            self.__update_mapping("topic_article", self.ResourceUrn(topic["id"]), topic, self.__cli.update_topic)

    def __update_mapping(self, resource_type, resource_urn, resource, update_resource_cb):
        api_id = self.__get_api_id(resource_type, resource_urn.id)
        if not api_id:
            warning_message("Failed to update content uri for {} {} because api id can not be found (article could not be imported, or learningpath is not yet imported)".format(resource_type, resource_urn))
            return

        new_content_uri = "urn:{}:{}".format("learningpath" if resource_type == "learning-path" else "article", api_id)
        old_content_uri = resource.get("contentUri", None)
        if old_content_uri and not self.force_overwrite_content_uri:
            milestone_message("content uri for {} {} is already set to '{}' - skipping".format(resource_type, resource_urn, old_content_uri))
            return
        elif old_content_uri == new_content_uri:
            milestone_message("content uri for {} {} is already set to correct value".format(resource_type, resource_urn))
            return

        resource["contentUri"] = new_content_uri

        update_status = update_resource_cb(resource_urn.urn, resource)
        if update_status.status_code != 204:
            warning_message("Failed to update {} - {}: {}".format(resource_type, update_status.status_code, update_status.text))
        else:
            milestone_message("Updated contentId in {} {} to {}".format(resource_type, resource_urn, new_content_uri))

    def start(self):
        self.__update_resources()
        self.__update_topics()
