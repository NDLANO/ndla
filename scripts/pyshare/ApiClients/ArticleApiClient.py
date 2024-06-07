from requests import Response

from .ApiClientBase import ApiClientBase, InternApiClientBase


class ArticleApiClient(ApiClientBase):
    def __init__(self, env: str):
        ApiClientBase.__init__(self, env)

    def __get_by_language(self, lst: list, lang: str) -> dict | None:
        return next((obj for obj in lst if obj["language"] == lang), None)

    def search_articles(
        self, query: str, page: int, page_size: int = 100, ids: str = ""
    ) -> Response:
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

    def __init__(self, env: str):
        InternApiClientBase.__init__(self, env, "article-api", 80, 30002)

    def get_embed_urls_by_subject(self, external_subject_id: str) -> dict | None:
        c = self.get("/intern/embedurls/{}".format(external_subject_id))
        if c.status_code == 200:
            return c.json()
        return None

    def get_article_dumps(self, page_no: int, page_size: int) -> dict | None:
        c = self.get("/intern/dump/article", {"page": page_no, "page-size": page_size})
        if c.status_code == 200:
            return c.json()
        return None
