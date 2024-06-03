from .ApiClientBase import InternApiClientBase, ApiClientBase


class LearningpathApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)

    def copy_with_current_title(self, learningpath_id):
        lp = self.get(f"/learningpath-api/v2/learningpaths/{learningpath_id}")
        if lp.status_code == 200:
            title_obj = lp.json().get("title")
            title = title_obj.get("title")
            language = title_obj.get("language")
            return self.copy_learningpath(learningpath_id, title, language)
        return lp

    def copy_learningpath(self, learningpath_id, title, language):
        return self.post(
            f"/learningpath-api/v2/learningpaths/{learningpath_id}/copy/",
            data={"title": title, "language": language},
        )


class LearningpathInternApiClient(InternApiClientBase):
    default_content_type = "learningpath"
    dump_params = {"only-published": "false"}

    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "learningpath-api", 80, 30008)

    def get_new_id_from_old(self, old_id):
        return self.get("/intern/id/{}".format(old_id))

    def import_learningpath(self, node_id, import_id):
        response = self.post(
            "/intern/import/{}".format(node_id), params={"importId": import_id}
        )
        if response.status_code == 200:
            return response.json()
        raise Exception(
            "Failed to import node {}: HTTP status code={}, message from server={}".format(
                node_id, response.status_code, response.text
            )
        )

    def get_languages(self, id):
        c = self.get(
            "/learningpath-api/v2/learningpaths/{}".format(id), params={"language": "*"}
        )
        if c.status_code == 200:
            json = c.json()
            language_dict = {lang: None for lang in json.get("supportedLanguages", [])}
            language_dict["default"] = json.get("title", {}).get("title", None)
            return language_dict
        return {}

    def get_titles(self, api_id):
        language_dict = self.get_languages(api_id)
        for lang in language_dict:
            title = language_dict.get(lang)
            if not title:
                c = self.get(
                    "/learningpath-api/v2/learningpaths/{id}".format(id=api_id),
                    params={"language": lang},
                )
                if c.status_code == 200:
                    language_dict[lang] = c.json().get("title", {}).get("title")
        return language_dict

    def search_learningpaths(self, query, page, page_size=100, ids=""):
        c = self.get(
            "/learningpath-api/v2/learningpaths/",
            params={
                "language": "*",
                "page-size": page_size,
                "page": page,
                "query": query,
                "ids": ids,
            },
        )
        return c
