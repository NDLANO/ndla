from ApiClientBase import ApiClientBase, InternApiClientBase
from ..ndla_utils import fail_with_message

class ArticleApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)

        self.__content = {}

    def __get_content(self, article_id):
        if article_id in self.__content:
            return self.__content[article_id]


        c = self.__content[article_id] = self.client.request("/article-api/v1/articles/{}".format(article_id))
        return c

    def __get_by_language(self, lst, lang):
        return next((obj for obj in lst if obj["language"] == lang), None)

    def get_introduction(self, article_id, lang):
        try:
            c = self.__get_content(article_id)
        except:
            return None
        return (self.__get_by_language(c["introduction"], lang) or {}).get("introduction", None)

    def get_content(self, article_id, lang):
        try:
            c = self.__get_content(article_id)
        except:
            return None
        return self.__get_by_language(c["content"], lang).get("content", None)

    def get_languages(self, article_id):
        try:
            c = self.__get_content(article_id)
        except:
            return None
        return [content["language"] for content in c["content"]]

    def get_new_id_from_old_id(self, old_ndla_id):
        return self.get("/intern/externalidtonewid/{}".format(old_ndla_id)).text

class ArticleApiInternClient(InternApiClientBase):
    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "article-api", 80, 30002)

    def get_new_id_from_old(self, old_id):
        return self.get("/intern/id/{}".format(old_id))

    def import_node(self, node_id, num_retries=1):
        for i in range(0, num_retries + 1):
            response = self.post("/intern/import/{}".format(node_id), None, timeout=60*3)
            if response.status_code == 200:
                return response.json()
        raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
            node_id, response.status_code, response.text.encode("utf-8")))

    # Look for the message in the response containing new node id; Success_messages looks like: "Successfully imported node node_id: new_id"
    def get_article_id_from_import_status(self, node_id, import_status):
        success_message = [x for x in import_status["messages"] if "Successfully imported node {}:".format(node_id) in x][0].split()
        node_id, new_id = success_message[-2].replace(":", ""), success_message[-1]

        if node_id != node_id:
            fail_with_message("BUG: {} does not equal".format(node_id, node_id))

        return new_id

    def get_all_imported_article_nodes(self):
        response = self.get("/intern/ids")
        json_response = response.json()
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve node ids from article api. The error was: {}".format(str(json_response)))
        return json_response

    def get_introduction(self, id, lang):
        c = self.get("/article-api/v2/articles/{}?language={}".format(id, lang))
        if c.status_code == 200:
            return c.json().get("introduction", {}).get("introduction", None)
        return None

    def get_content(self, id, lang):
        c = self.get("/article-api/v2/articles/{}?language={}".format(id, lang))
        if c.status_code == 200:
            return c.json()["content"]["content"]
        return None

    def get_languages(self, id):
        c = self.get("/article-api/v2/articles/{}".format(id))
        if c.status_code == 200:
            return c.json()["supportedLanguages"]
        return None

    def get_embed_urls_by_subject(self, external_subject_id):
        c = self.get("/intern/embedurls/{}".format(external_subject_id))
        if c.status_code == 200:
            return c.json()
        return None

    def get_article_dumps(self, page_no, page_size):
        c = self.get("/intern/articles", {"page": page_no, "page-size": page_size})
        if c.status_code == 200:
            return c.json()
        return None
