from requests import Response

from .ApiClientBase import ApiClientBase


class SearchApiClient(ApiClientBase):
    def __init__(self, env: str):
        ApiClientBase.__init__(self, env)

    def search_articles(
        self, query: str, page: int, page_size: int = 100, ids: str = ""
    ) -> Response:
        c = self.get(
            "/search-api/v1/search",
            params={
                "language": "*",
                "page-size": page_size,
                "page": page,
                "query": query,
                "ids": ids,
            },
        )
        return c

    def search_editorial(
        self,
        query: str = "",
        page: int = 1,
        page_size: int = 100,
        ids: str = "",
        embedResource: str = "",
        embedId: str = "",
    ) -> Response:
        c = self.get(
            "/search-api/v1/search/editorial",
            params={
                "language": "*",
                "page-size": page_size,
                "page": page,
                "query": query,
                "ids": ids,
                "embed-resource": embedResource,
                "embed-id": embedId,
            },
        )
        return c
