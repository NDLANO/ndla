from .ApiClientBase import InternApiClientBase


class ImageApiInternClient(InternApiClientBase):
    def __init__(self, env):
        InternApiClientBase.__init__(self, env, "image-api", 80, 30001)

    def import_image(self, node_id, num_retries=1):
        for i in range(0, num_retries + 1):
            response = self.post("/intern/import/{}".format(node_id), None, timeout=60*3)
            if response.status_code == 200:
                return response.json()
        raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
            node_id, response.status_code, response.text))

    def get_sorted_dump(self, content_type='image', page_size=1000):
        return super().get_sorted_dump(content_type, page_size)

    def post_dump(self, dump, content_type='image'):
        return super().post_dump(dump, content_type)

    def get_id_from_external_id(self, node_id):
        resp = self.get("/intern/extern/{}".format(node_id))
        if resp.status_code != 200:
            return None
        return resp.json()["id"]
