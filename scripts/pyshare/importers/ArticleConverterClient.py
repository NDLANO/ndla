from ApiClientBase import ApiClientBase

class ArticleConverterClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)

        self.__content = {}

    def __get_content(self, article_id, lang="nb"):
        if article_id in self.__content:
            return self.__content[article_id]

        c = self.__content[article_id] = self.client.request("/article-converter/raw/{}/{}".format(lang, article_id))
        return c

    def get_content(self, article_id, lang):
        return self.__get_content(article_id, lang)["content"]

