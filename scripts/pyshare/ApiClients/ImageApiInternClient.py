from .ApiClientBase import InternApiClientBase


class ImageApiInternClient(InternApiClientBase):
    default_content_type = "image"

    def __init__(self, env):
        super().__init__(env, "image-api", dest_port=80, local_port=30001)

    def import_image(self, node_id, num_retries=1):
        for i in range(0, num_retries + 1):
            response = self.post(
                "/intern/import/{}".format(node_id), None, timeout=60 * 3
            )
            if response.status_code == 200:
                return response.json()
        raise Exception(
            "Failed to import node {}: HTTP status code={}, message from server={}".format(
                node_id, response.status_code, response.text
            )
        )

    def get_id_from_external_id(self, node_id):
        resp = self.get("/intern/extern/{}".format(node_id))
        if resp.status_code != 200:
            return None
        return resp.json()["id"]
