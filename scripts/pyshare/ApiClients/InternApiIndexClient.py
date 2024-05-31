from requests import Response

from .ApiClientBase import InternApiClientBase


class InternApiIndexClient(InternApiClientBase):
    def __init__(self, env: str, component_name: str, local_bind_port: int):
        InternApiClientBase.__init__(self, env, component_name, 80, local_bind_port)

    def index(self, delete: bool = False, num_shards: int | None = None) -> Response:
        if num_shards:
            params = {"numShards": num_shards}
        else:
            params = {}

        if delete:
            return self.delete("/intern/index")
        else:
            return self.post("/intern/index", params=params, data={})
