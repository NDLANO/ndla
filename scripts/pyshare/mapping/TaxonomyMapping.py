from json import dumps, loads
from ..ApiClients import TaxonomyApiClient, ArticleApiInternClient, LearningpathInternApiClient
from ..ndla_utils import warning_message, milestone_message

class TaxonomyMapping:
    def __init__(self, settings):
        self.__cli = TaxonomyApiClient(settings["env"])
        self.__article_cli = ArticleApiInternClient(settings["env"])
        self.__learningpath_cli = LearningpathInternApiClient(settings["env"])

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

    def start(self):
        mappings = self.__cli.get_resource_resourcetypes()

        for res_type in mappings:
            type_id = res_type["resourceTypeId"].split(":")[-1]
            resource_id = res_type["resourceId"]
            resource = self.__cli.get_resource(resource_id)

            if resource["contentUri"]:
                milestone_message("content uri for resource {} is already set - skipping".format(resource_id))
                continue

            api_id = self.__get_api_id(type_id, resource_id.split(":")[-1])
            if not api_id:
                warning_message("Failed to update content uri for resource {} because api id can not be found (article could not be imported, or learningpath is not yet imported)".format(resource_id))
                continue

            new_content_uri = "urn:{}:{}".format("learningpath" if type_id == "learning-path" else "article", api_id)
            resource["contentUri"] = new_content_uri

            update_status = self.__cli.update_resource(resource_id, resource)
            if update_status.status_code != 204:
                warning_message("Failed to update resource - {}: {}".format(update_status.status_code, update_status.text))
            else:
                milestone_message("Updated contentId in resource {} to {}".format(resource_id, new_content_uri))

