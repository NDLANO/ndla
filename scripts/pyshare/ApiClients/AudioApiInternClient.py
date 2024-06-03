from .ApiClientBase import InternApiClientBase


class AudioApiInternClient(InternApiClientBase):
    default_content_type = "audio"

    def __init__(self, env):
        super().__init__(env, "audio-api", dest_port=80, local_port=30014)

    def import_audio(self, node_id, num_retries=1):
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
