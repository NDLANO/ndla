from uuid import UUID
from ..ApiClients import TaxonomyApiClient, ArticleApiInternClient, LearningpathInternApiClient, MigrationApiClient, \
    ArticleImportInternClient
from ..ndla_utils import warning_message, milestone_message, info_message, error_message
from multiprocessing.dummy import Pool


class TaxonomyMapping:
    def __init__(self, settings):
        self.__cli = TaxonomyApiClient(settings["env"])
        self.__article_cli = ArticleApiInternClient(settings["env"])
        self.__article_imp_cli = ArticleImportInternClient(settings["env"], force_update_articles=False)
        self.__learningpath_cli = LearningpathInternApiClient(settings["env"])
        self.__migration_cli = MigrationApiClient()
        self.__nodes_to_map = settings.get("nodes-to-map", []) or ([settings["node_id"]] if settings.get("node_id") else [])
        self.__only_map_nodes_in_list = settings.get("only-map-imported", False) or bool(self.__nodes_to_map)

    def __get_article_id(self, main_nid):
        ret = self.__article_cli.get_new_id_from_old(main_nid)
        if ret.status_code == 200:
            return ret.json()

        try:
            import_resp = self.__article_imp_cli.import_node(main_nid)
            if import_resp.status_code == 200:
                return self.__article_imp_cli.get_article_id_from_import_status(main_nid, import_resp.json())
        except:
            pass

        return None

    def __get_learningpath_id(self, external_id):
        package_id = self.__migration_cli.get_package_id(external_id)
        ret = self.__learningpath_cli.get_new_id_from_old(package_id)
        if ret.status_code == 200:
            return ret.json()
        return None

    def __get_learningpath_name(self, internal_id, lang):
        return self.__learningpath_cli.get_title(internal_id, lang)

    def __get_article_name(self, internal_id, lang):
        return self.__article_cli.get_title(internal_id, lang)

    def __get_api_id(self, type_id, resource_id):
        if type_id == "package":
            return self.__get_learningpath_id(resource_id)
        else:
            return self.__get_article_id(resource_id)

    def __get_api_name(self, type_id, api_id):
        if type_id == "package":
            return self.__get_learningpath_name(api_id, "all")
        else:
            return self.__get_article_name(api_id, "all")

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

    def __update_resource(self, resource):
        resource_urn = self.ResourceUrn(resource["id"])
        type_id, main_nid = self.__migration_cli.get_node_type_and_id(resource_urn.id)
        if not type_id or not main_nid:
            warning_message(u"Node with id {} does not exist. Skipping".format(resource_urn))
        else:
            self.__update_mapping(type_id, resource_urn, resource, main_nid, self.__cli.update_resource)

    def __update_resources(self):
        resources = self.__cli.get_resources()
        resources_to_map = [res for res in resources if self.ResourceUrn(res["id"]).id in self.__nodes_to_map] \
            if self.__only_map_nodes_in_list else resources

        info_message("Updating taxonomy mapping for {} resources".format(len(resources_to_map)))

        p = Pool(processes=20)
        p.map(self.__update_resource, resources_to_map)

    def __update_topic(self, topic):
        topic_urn = self.ResourceUrn(topic["id"])
        type_id, main_nid = self.__migration_cli.get_node_type_and_id(topic_urn.id)
        if not type_id or not main_nid:
            warning_message(u"Node with id {} does not exist. Skipping".format(topic_urn))
        else:
            self.__update_mapping(type_id, topic_urn, topic, main_nid, self.__cli.update_topic)

    def __update_topics(self):
        topics = self.__cli.get_topics()
        topics_to_map = [top for top in topics if self.ResourceUrn(top["id"]).id in self.__nodes_to_map] \
            if self.__only_map_nodes_in_list else topics
        info_message("Updating taxonomy mapping for {} topics".format(len(topics_to_map)))

        p = Pool(processes=20)
        p.map(self.__update_topic, topics_to_map)

    def is_imported_node_resource(self, resource_urn):
        try:
            UUID(resource_urn.id)
        except:
            return True
        return False

    def __update_mapping(self, resource_type, resource_urn, resource, main_nid, update_resource_cb):
        old_content_uri = resource.get("contentUri", None)
        old_name = resource.get("name", None)
        if not self.is_imported_node_resource(resource_urn):
            info_message(u"The resource {} is not an imported mapping. Ignoring...".format(resource_urn.urn))
            return

        api_id = self.__get_api_id(resource_type, main_nid)
        if not api_id and old_content_uri:
            warning_message(
                u"The article/learningpath for {} {} was not found. Setting contentUri to None".format(resource_type,
                                                                                                       resource_urn))
            new_content_uri = None
        elif not api_id and not old_content_uri:
            warning_message(
                u"Failed to update content uri for {} {} because api id can not be found "
                u"(article could not be imported, or learningpath is not yet imported)"
                .format(resource_type, resource_urn))
            return
        else:
            new_content_uri = u"urn:{}:{}"\
                .format("learningpath" if resource_type == "package" else "article", api_id)

        resource_name = self.__get_api_name(resource_type, api_id)
        if resource_name:
            new_name = resource_name
        else:
            new_name = resource["name"]
            new_content_uri = None
            warning_message(u"Name for {} {} not found in api at id '{}', setting contentUri to None"
                            .format(resource_type, resource_urn, api_id, old_name))

        if old_content_uri == new_content_uri and old_name == new_name:
            milestone_message(
                u"content uri and name for {} {} is already set to correct values".format(resource_type, resource_urn))
            return

        resource["name"] = new_name
        resource["contentUri"] = new_content_uri

        update_status = update_resource_cb(resource_urn.urn, resource)
        if update_status.status_code != 204:
            error_message(
                u"Failed to update {} - {}: {}".format(resource_type, update_status.status_code, update_status.text))
        else:
            milestone_message(u"Updated contentUri in {} {} to {}, and updated name to {}"
                              .format(resource_type, resource_urn, new_content_uri, new_name))

    def start(self):
        self.__update_resources()
        self.__update_topics()
