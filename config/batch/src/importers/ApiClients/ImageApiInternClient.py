from .ApiClientBase import InternApiClientBase
from ..settings import intern_image_api_host

class ImageApiInternClient(InternApiClientBase):
    def __init__(self):
        InternApiClientBase.__init__(self, intern_image_api_host)

    def import_image(self, node_id, num_retries=1):
        for i in range(0, num_retries + 1):
            response = self.post("/intern/import/{}".format(node_id), None, timeout=60*3)
            if response.status_code == 200:
                return response.json()
        raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
            node_id, response.status_code, response.text))

    def get_id_from_external_id(self, node_id):
        resp = self.get("/intern/extern/{}".format(node_id))
        if resp.status_code != 200:
            return None
        return resp.json()["id"]
