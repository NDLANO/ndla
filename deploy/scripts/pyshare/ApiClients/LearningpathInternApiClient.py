from typing import Any, ClassVar, cast

from requests import Response

from ..exceptions import NdlaError
from .ApiClientBase import ApiClientBase, InternApiClientBase


class LearningpathApiClient(ApiClientBase):
    def __init__(self, env: str):
        ApiClientBase.__init__(self, env)

    def copy_with_current_title(self, learningpath_id: int) -> Response:
        lp = self.get(f"/learningpath-api/v2/learningpaths/{learningpath_id}")
        if lp.status_code == 200:
            title_obj = lp.json().get("title")
            title = title_obj.get("title")
            language = title_obj.get("language")
            return self.copy_learningpath(learningpath_id, title, language)
        return lp

    def copy_learningpath(
        self, learningpath_id: int, title: str, language: str
    ) -> Response:
        return self.post(
            f"/learningpath-api/v2/learningpaths/{learningpath_id}/copy/",
            data={"title": title, "language": language},
        )


class LearningpathInternApiClient(InternApiClientBase):
    default_content_type = "learningpath"
    dump_params: ClassVar[dict[str, str]] = {"only-published": "false"}

    def __init__(self, env: str):
        InternApiClientBase.__init__(self, env, "learningpath-api", 80, 30008)

    def get_new_id_from_old(self, old_id: int) -> Response:
        return self.get(f"/intern/id/{old_id}")

    def import_learningpath(self, node_id: int, import_id: str) -> dict[Any, Any]:
        response = self.post(
            f"/intern/import/{node_id}", params={"importId": import_id}
        )
        if response.status_code == 200:
            return cast(dict[Any, Any], response.json())
        raise NdlaError(
            f"Failed to import node {node_id}: HTTP status code={response.status_code}, message from server={response.text}"
        )

    def get_languages(self, id: int) -> dict[Any, Any]:
        c = self.get(
            f"/learningpath-api/v2/learningpaths/{id}", params={"language": "*"}
        )
        if c.status_code == 200:
            json = c.json()
            language_dict = {lang: None for lang in json.get("supportedLanguages", [])}
            language_dict["default"] = json.get("title", {}).get("title", None)
            return language_dict
        return {}

    def search_learningpaths(
        self, query: str, page: int, page_size: int = 100, ids: str = ""
    ) -> Response:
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
