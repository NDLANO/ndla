from .ApiClientBase import InternApiClientBase, ApiClientBase
from ..ndla_utils import fail_with_message


class DraftApiInternClient(InternApiClientBase):
    default_content_type = "article"

    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "draft-api", 80, 30022)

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

    def get_article_dumps(self, page_no, page_size):
        c = self.get("/intern/dump/article", {"page": page_no, "page-size": page_size})
        if c.status_code == 200:
            return c.json()
        return None


class DraftApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)

    def partial_publish_articles(self, payload_object):
        return self.post("/draft-api/v1/drafts/partial-publish/", data=payload_object)

    def copy_article(self, article_id):
        return self.post(
            f"/draft-api/v1/drafts/clone/{article_id}",
            params={"copied-title-postfix": False, "fallback": True},
        )

    def create_article(self, article):
        return self.post("/draft-api/v1/drafts/", data=article)

    def publish_article(self, article_id, import_publish=True):
        return self.update_article_status(article_id, "PUBLISHED", import_publish)

    def archive_article(self, article_id, import_publish=True):
        return self.update_article_status(article_id, "ARCHIVED", import_publish)

    def update_article_status(self, article_id, status, import_publish=True):
        return self.put(
            f"/draft-api/v1/drafts/{article_id}/status/{status}",
            data={},
            params={"import_publish": import_publish},
        )
