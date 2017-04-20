from sys import argv
from ApiClientBase import ApiClientBase
from BeautifulSoup import BeautifulSoup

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
        c = self.__get_content(article_id)
        return [content["language"] for content in c["content"]]

if __name__ == "__main__":
    env = argv[1]
    print env
    c = ArticleApiClient(env).get_content(5074, "nb")
    print BeautifulSoup(c)#.prettify()