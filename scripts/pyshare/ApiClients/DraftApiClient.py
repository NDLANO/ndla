from typing import cast, Any

from requests import Response

from .ApiClientBase import InternApiClientBase, ApiClientBase
from ..Articles.PartialPublishPayload import PartialPublishPayload
from ..ndla_utils import fail_with_message


class DraftApiInternClient(InternApiClientBase):
    default_content_type = "article"

    def __init__(self, env: str):
        InternApiClientBase.__init__(self, env, "draft-api", 80, 30022)

    def get_all_imported_article_nodes(self) -> dict[Any, Any]:
        response = self.get("/intern/ids")
        json_response = response.json()
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve node ids from article api. The error was: {}".format(
                    str(json_response)
                )
            )
        return cast(dict[Any, Any], json_response)

    def get_article_dumps(self, page_no: int, page_size: int) -> dict[Any, Any] | None:
        c = self.get("/intern/dump/article", {"page": page_no, "page-size": page_size})
        if c.status_code == 200:
            return cast(dict[Any, Any], c.json())
        return None

    def import_article(self, article: dict[Any, Any]) -> Response:
        return self.post("/intern/dump/article", data=article)


class DraftApiClient(ApiClientBase):
    def __init__(self, env: str):
        ApiClientBase.__init__(self, env)

    def partial_publish_articles(
        self, payload_object: PartialPublishPayload
    ) -> Response:
        return self.post(
            "/draft-api/v1/drafts/partial-publish/",
            data=cast(dict[Any, Any], payload_object),
        )

    def copy_article(self, article_id: int | str) -> Response:
        return self.post(
            f"/draft-api/v1/drafts/clone/{article_id}",
            params={"copied-title-postfix": False, "fallback": True},
        )

    def create_article(self, article: dict[Any, Any]) -> Response:
        return self.post("/draft-api/v1/drafts/", data=article)

    def publish_article(
        self, article_id: int | str, import_publish: bool = True
    ) -> Response:
        return self.update_article_status(article_id, "PUBLISHED", import_publish)

    def archive_article(self, article_id: int, import_publish: bool = True) -> Response:
        return self.update_article_status(article_id, "ARCHIVED", import_publish)

    def update_article_status(
        self, article_id: int | str, status: str, import_publish: bool = True
    ) -> Response:
        return self.put(
            f"/draft-api/v1/drafts/{article_id}/status/{status}",
            data={},
            params={"import_publish": import_publish},
        )
