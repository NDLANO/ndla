from typing import Any, cast

from requests import Response

from .ApiClientBase import ApiClientBase, InternApiClientBase


class ArticleApiClient(ApiClientBase):
    def __init__(self, env: str):
        ApiClientBase.__init__(self, env)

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

    def get_embed_urls_by_subject(
        self, external_subject_id: str
    ) -> dict[Any, Any] | None:
        c = self.get("/intern/embedurls/{}".format(external_subject_id))
        if c.status_code == 200:
            return cast(dict[Any, Any], c.json())
        return None

    def get_article_dumps(self, page_no: int, page_size: int) -> dict[Any, Any] | None:
        c = self.get("/intern/dump/article", {"page": page_no, "page-size": page_size})
        if c.status_code == 200:
            return cast(dict[Any, Any], c.json())
        return None
