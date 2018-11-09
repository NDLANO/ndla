from .ApiClientBase import InternApiClientBase
from ..settings import intern_learningpath_api_host 

class LearningpathInternApiClient(InternApiClientBase):
    def __init__(self):
        InternApiClientBase.__init__(self, intern_learningpath_api_host)

    def get_new_id_from_old(self, old_id):
        return self.get("/intern/id/{}".format(old_id))

    def import_learningpaths(self):
        return self.post("/intern/import", None)

    def import_learningpath(self, node_id):
        response = self.post("/intern/import/{}".format(node_id), None)
        if response.status_code == 200:
            return response.json()
        raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
            node_id, response.status_code, response.text))

    def get_languages(self, id):
        c = self.get("/learningpath-api/v2/learningpaths/{}".format(id), params={"language": "all"})
        if c.status_code == 200:
            json = c.json()
            language_dict = {lang: None for lang in json.get("supportedLanguages", [])}
            language_dict['default'] = json.get("title", {}).get("title", None)
            return language_dict
        return {}

    def get_titles(self, api_id):
        language_dict = self.get_languages(api_id)
        for lang in language_dict:
            title = language_dict.get(lang)
            if not title:
                c = self.get("/learningpath-api/v2/learningpaths/{id}".format(id=api_id), params={"language": lang})
                if c.status_code == 200:
                    language_dict[lang] = c.json().get("title", {}).get("title")
        return language_dict
