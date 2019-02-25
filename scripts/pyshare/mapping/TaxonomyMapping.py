
import datetime
from uuid import UUID,uuid4
from ..ApiClients import TaxonomyApiClient, LearningpathInternApiClient, MigrationApiClient, \
    ArticleImportInternClient, ArticleApiClient, ArticleApiInternClient
from ..ndla_utils import warning_message, milestone_message, info_message, error_message, print_bullet_list
from ..ndla_settings import ndla_frontend_host
from multiprocessing.dummy import Pool


class TaxonomyMapping:
    def __init__(self, settings):
        self.env = settings["env"]
        self.__cli = TaxonomyApiClient(settings["env"])
        self.__article_cli = ArticleApiClient(settings["env"])
        self.__article_internal_cli = ArticleApiInternClient(settings["env"])
        self.__article_imp_cli = ArticleImportInternClient(settings["env"], force_update_articles=False, import_id=uuid4())
        self.__learningpath_cli = LearningpathInternApiClient(settings["env"])
        self.__migration_cli = MigrationApiClient()
        self.__nodes_to_map = settings.get("node-id-list", []) or (
            [settings["node_id"]] if settings.get("node_id") else [])
        self.__only_map_nodes_in_list = settings.get("only-map-imported", False) or bool(self.__nodes_to_map)
        self.__force_update_taxonomy = settings.get("force-update-articles", False)

    def __get_article_id(self, main_nid):
        article_id = self.__article_cli.get_new_id_from_old(main_nid)
        if article_id:
            return article_id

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

    def __get_learningpath_names(self, internal_id):
        return self.__learningpath_cli.get_titles(internal_id)

    def __get_article_names(self, internal_id):
        return self.__article_cli.get_titles(internal_id)

    def __get_api_id(self, type_id, resource_id):
        if type_id == "package":
            return self.__get_learningpath_id(resource_id)
        else:
            return self.__get_article_id(resource_id)

    def __get_api_names(self, type_id, api_id):
        """Returns a title dictionary"""
        if type_id == "package":
            return self.__get_learningpath_names(api_id)
        else:
            return self.__get_article_names(api_id)

    class ResourceUrn:
        def __init__(self, urn):
            self.__urn = str(urn)

        def __str__(self):
            return self.urn

        @property
        def urn(self):
            return self.__urn

        @property
        def id(self):
            return self.__urn.split(":")[-1]

    @staticmethod
    def __print_status(statuses):
        if not isinstance(statuses, list):
            statuses = [statuses]

        for status in statuses:
            if status["error"]:
                error_message(status["message"])
            else:
                milestone_message(status["message"])

    def __write_error_status_to_file(self, statuses, file):
        for status in statuses:
            if not status["error"]:
                continue

            messages = []
            resource_path = status["resource"].get("path")
            if not resource_path:
                messages += ["Feltet 'path' er ikke satt"]

            host = ndla_frontend_host(self.env)
            url = "http://{}/subjects{}".format(host, resource_path or "")
            messages += ["Kunne ikke sette contentUri for ressurs {}: {}\n".format(url, status.get("message"))]
            print_bullet_list([status["resource"]["id"], messages], stream=file)

    def __update_resource(self, resource):
        resource_urn = self.ResourceUrn(resource["id"])
        type_id, main_nid = self.__migration_cli.get_node_type_and_id(resource_urn.id)
        if not type_id or not main_nid:
            return {
                "error": True,
                "message": "Node with id {} does not exist. Skipping".format(resource_urn),
                "resource": resource,
            }
        else:
            try:
                status = self.__update_mapping(type_id,
                                               resource_urn,
                                               resource,
                                               main_nid,
                                               self.__cli.update_resource,
                                               self.__cli.put_resource_translation,
                                               self.__cli.delete_resource_translation,
                                               self.__cli.get_resource_translations)
                status["resource"] = resource
                status["error"] = status["error"] or resource.get("path", False) is False
                return status
            except Exception as ex:
                return {
                    "error": True,
                    "message": "Failed to update taxonomy resource for id {}: {}".format(resource_urn, ex),
                    "resource": resource
                }

    def __update_resources(self, error_file):
        resources = self.__cli.get_resources()
        resources_to_map = [res for res in resources if self.ResourceUrn(res["id"]).id in self.__nodes_to_map] \
            if self.__only_map_nodes_in_list else resources

        info_message("Updating taxonomy mapping for {} resources".format(len(resources_to_map)))

        p = Pool(processes=10)
        results = [p.apply_async(self.__update_resource, (r,), callback=self.__print_status) for r in resources_to_map]
        p.close()
        p.join()

        self.__write_error_status_to_file([r.get() for r in results], error_file)

    def __update_topic(self, topic):
        topic_urn = self.ResourceUrn(topic["id"])
        try:
            type_id, main_nid = self.__migration_cli.get_node_type_and_id(topic_urn.id)
        except Exception:
            return {
                "error": True,
                "message": "Failed to fetch node with id {} from migration-api. Skipping".format(topic_urn),
                "resource": topic
            }
        if not type_id or not main_nid:
            return {
                "error": True,
                "message": "Node with id {} does not exist. Skipping".format(topic_urn),
                "resource": topic
            }
        else:
            try:
                status = self.__update_mapping(type_id,
                                               topic_urn,
                                               topic,
                                               main_nid,
                                               self.__cli.update_topic,
                                               self.__cli.put_topic_translation,
                                               self.__cli.delete_topic_translation,
                                               self.__cli.get_topic_translations)
                status["resource"] = topic
                status["error"] = status["error"] or topic.get("path", False) is False
                return status
            except Exception as ex:
                return {
                    "error": True,
                    "message": "Failed to update taxonomy resource for id {}: {}".format(topic_urn, ex),
                    "resource": topic
                }

    def __update_topics(self, error_file):
        topics = self.__cli.get_topics()
        topics_to_map = [top for top in topics if self.ResourceUrn(top["id"]).id in self.__nodes_to_map] \
            if self.__only_map_nodes_in_list else topics
        info_message("Updating taxonomy mapping for {} topics".format(len(topics_to_map)))

        p = Pool(processes=10)
        results = [p.apply_async(self.__update_topic, (t,), callback=self.__print_status) for t in topics_to_map]
        p.close()
        p.join()
        self.__write_error_status_to_file([r.get() for r in results], error_file)

    @staticmethod
    def is_imported_node_resource(resource_urn):
        try:
            UUID(resource_urn.id)
        except:
            return True
        return False

    @staticmethod
    def __print_lang_msg(print_func, urn, language_list, message):
        if language_list:
            print_func(message.format(urn=urn, langs="','".join(language_list)))

    def __update_translations(self, urn, lang_dict, put_translation, delete_translation, get_translations):
        translations = get_translations(urn)
        taxonomy_translation_dict = {t["language"]: t["name"] for t in translations.json()} if \
            translations.status_code in range(200, 300) else {}

        if self.__force_update_taxonomy:
            for trans in taxonomy_translation_dict:
                delete_translation(urn, trans)
            taxonomy_translation_dict = {}

        titles_in_api = [
            (language.replace("unknown", "unk"), lang_dict[language])
            for language in lang_dict
            if lang_dict.get(language) and language != "default"
        ]

        titles_not_in_api = [
            language for language in lang_dict
            if not lang_dict.get(language) and language != "default"
        ]

        fail, success, already_correct = [], [], []

        for (language, title) in titles_in_api:
            if taxonomy_translation_dict.get(language) != title:
                r = put_translation(urn, language, title)
                if r.status_code in range(200, 300):
                    success.append(language)
                else:
                    fail.append(language)
            else:
                already_correct.append(language)

        self.__print_lang_msg(info_message, urn, titles_not_in_api,
                              "Titles were not found in api for some supported languages for '{urn}' ('{langs}')")

        self.__print_lang_msg(milestone_message, urn, already_correct,
                              "Titles for {urn} were already correct for language(s): '{langs}'")

        self.__print_lang_msg(milestone_message, urn, success,
                              "Titles for {urn} were successfully updated in language(s): '{langs}'")

        self.__print_lang_msg(warning_message, urn, fail,
                              "Titles for {urn} failed to update in language(s): '{langs}'")

    def __update_mapping(self,
                         resource_type,
                         resource_urn,
                         resource,
                         main_nid,
                         update_resource_cb,
                         put_translation,
                         delete_translation,
                         get_translations):
        old_content_uri = resource.get("contentUri", None)
        old_name = resource.get("name", None)
        if not self.is_imported_node_resource(resource_urn):
            info_message("The resource {} is not an imported mapping. Ignoring...".format(resource_urn.urn))
            return

        api_id = self.__get_api_id(resource_type, main_nid)
        if not api_id and old_content_uri:
            warning_message(
                "The article/learningpath for {} {} was not found. Setting contentUri to None".format(resource_type,
                                                                                                       resource_urn))
            new_content_uri = None
        elif not api_id and not old_content_uri:
            return {
                "error": True,
                "message": "Failed to update content uri for {} {} because api id can not be found "
                           "(article could not be imported, or learningpath is not yet imported)".format(resource_type,
                                                                                                          resource_urn)
            }
        else:
            new_content_uri = "urn:{}:{}" \
                .format("learningpath" if resource_type == "package" else "article", api_id)

        language_dictionary = self.__get_api_names(resource_type, api_id)
        default_name = language_dictionary.get("default")

        self.__update_translations(resource_urn, language_dictionary, put_translation, delete_translation, get_translations)

        if default_name:
            new_name = default_name
        else:
            new_name = resource["name"]
            new_content_uri = None
            warning_message(
                "Name for {resource_type} {urn} not found in api at id '{api_id}', setting contentUri to None"
                .format(resource_type=resource_type, urn=resource_urn, api_id=api_id))

        if old_content_uri == new_content_uri and old_name == new_name:
            return {
                "error": False,
                "message": "content uri and name for {} {} is already set to correct values".format(resource_type,
                                                                                                     resource_urn)
            }

        resource["name"] = new_name
        resource["contentUri"] = new_content_uri

        update_status = update_resource_cb(resource_urn.urn, resource)
        if update_status.status_code != 204:
            return {
                "error": True,
                "message": error_message(
                    "Failed to update {} - {} ({}): {}".format(resource_type, update_status.status_code,
                                                                update_status.url, update_status.text))
            }
        else:
            return {
                "error": False,
                "message": "Updated contentUri in {} {} to {}, and updated name to {}"
                    .format(resource_type, resource_urn, new_content_uri, new_name)
            }

    def start(self):
        timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
        filename = "taxonomy-mapping-errors-{}.txt".format(timestamp)
        with open(filename, "w") as f:
            info_message("Writing taxonomy-mapping errors to {}".format(filename))
            self.__update_resources(f)
            self.__update_topics(f)
        return filename
