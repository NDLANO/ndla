from .ApiClientBase import ApiClientBase, InternApiClientBase
from ..ndla_utils import fail_with_message


class ArticleApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)

    def __get_content(self, article_id, lang):
        return self.get(
            "/article-api/v2/articles/{}".format(article_id), {"language": lang}
        )

    def __get_by_language(self, lst, lang):
        return next((obj for obj in lst if obj["language"] == lang), None)

    def get_introduction(self, article_id, lang):
        try:
            c = self.__get_content(article_id, lang)
        except Exception:
            return None
        return (self.__get_by_language(c["introduction"], lang) or {}).get(
            "introduction", None
        )

    def get_content(self, article_id, lang):
        try:
            c = self.__get_content(article_id, lang)
        except Exception:
            return None
        return self.__get_by_language(c["content"], lang).get("content", None)

    def get_languages(self, id):
        c = self.get("/article-api/v2/articles/{}".format(id), params={"language": "*"})
        if c.status_code == 200:
            json = c.json()
            language_dict = {lang: None for lang in json.get("supportedLanguages", [])}
            language_dict["default"] = json.get("title", {}).get("title", None)
            return language_dict
        return {}

    def get_new_id_from_old(self, old_id):
        c = self.get("/article-api/v2/articles/external_id/{}".format(old_id))
        if c.status_code == 200:
            return c.json().get("id")
        return None

    def get_titles(self, api_id):
        language_dict = self.get_languages(api_id)
        for lang in language_dict:
            title = language_dict.get(lang)
            if not title:
                c = self.__get_content(api_id, lang)
                if c.status_code == 200:
                    language_dict[lang] = c.json().get("title", {}).get("title")
        return language_dict

    def search_articles(self, query, page, page_size=100, ids=""):
        c = self.get(
            "/article-api/v2/articles/",
            params={
                "language": "*",
                "page-size": page_size,
                "page": page,
                "query": query,
                "ids": ids,
            },
        )
        return c


class ArticleApiInternClient(InternApiClientBase):
    default_content_type = "article"

    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "article-api", 80, 30002)

    def get_new_id_from_old(self, old_id):
        return self.get("/intern/id/{}".format(old_id))

    def get_all_imported_article_nodes(self):
        response = self.get("/intern/ids")
        json_response = response.json()
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve node ids from article api. The error was: {}".format(
                    str(json_response)
                )
            )
        return json_response

    def get_title(self, id, lang):
        c = self.get(
            "/article-api/v2/articles/{}".format(id), params={"language": lang}
        )
        if c.status_code == 200:
            return c.json().get("title", {}).get("title", None)
        return None

    def get_introduction(self, id, lang):
        c = self.get("/article-api/v2/articles/{}".format(id), params={"language": "*"})
        if c.status_code == 200:
            return c.json().get("introduction", {}).get("introduction", None)
        return None

    def get_content(self, id, lang):
        c = self.get(
            "/article-api/v2/articles/{}".format(id), params={"language": lang}
        )
        if c.status_code == 200:
            return c.json()["content"]["content"]
        return None

    def get_embed_urls_by_subject(self, external_subject_id):
        c = self.get("/intern/embedurls/{}".format(external_subject_id))
        if c.status_code == 200:
            return c.json()
        return None

    def get_article_dumps(self, page_no, page_size):
        c = self.get("/intern/dump/article", {"page": page_no, "page-size": page_size})
        if c.status_code == 200:
            return c.json()
        return None
