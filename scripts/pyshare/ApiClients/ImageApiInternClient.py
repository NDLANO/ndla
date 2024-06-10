from typing import cast

from .ApiClientBase import InternApiClientBase


class ImageApiInternClient(InternApiClientBase):
    default_content_type = "image"

    def __init__(self, env: str):
        super().__init__(env, "image-api", dest_port=80, local_port=30001)

    def get_id_from_external_id(self, node_id: int) -> str | None:
        resp = self.get("/intern/extern/{}".format(node_id))
        if resp.status_code != 200:
            return None
        return cast(str, resp.json()["id"])
