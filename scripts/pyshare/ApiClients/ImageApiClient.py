from typing import Any, cast

from .ApiClientBase import ApiClientBase, InternApiClientBase


class ImageApiClient(ApiClientBase):
    def __init__(self, env: str):
        ApiClientBase.__init__(self, env)

    def get_image(self, id: str | int) -> dict[Any, Any] | None:
        image = self.get("/image-api/v2/images/{}".format(id))
        if image.status_code != 200:
            return None
        return cast(dict[Any, Any], image.json())

    def search_images(
        self,
        page: int = 1,
        page_size: int = 10,
        query: str | None = None,
        sort: str | None = None,
    ) -> dict[Any, Any] | None:
        result = self.get(
            "/image-api/v2/images/",
            {"page": page, "page-size": page_size, "query": query},
        )
        if result.status_code != 200:
            return None
        return cast(dict[Any, Any], result.json())


class ImageApiInternClient(InternApiClientBase):
    default_content_type = "image"

    def __init__(self, env: str):
        super().__init__(env, "image-api", dest_port=80, local_port=30001)

    def get_id_from_external_id(self, node_id: int) -> str | None:
        resp = self.get("/intern/extern/{}".format(node_id))
        if resp.status_code != 200:
            return None
        return cast(str, resp.json()["id"])
