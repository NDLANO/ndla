from ApiClientBase import InternApiClientBase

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
