from requests import Response

from .ApiClientBase import InternApiClientBase


class InternApiIndexClient(InternApiClientBase):
    def __init__(
        self,
        env: str,
        component_name: str,
        local_bind_port: int,
        dest_port: int = 80,
    ):
        InternApiClientBase.__init__(
            self, env, component_name, dest_port, local_bind_port
        )

    def index(
        self,
        delete: bool = False,
        num_shards: int | None = None,
        selected_index: str | None = None,
    ) -> Response:
        if num_shards:
            params = {"numShards": num_shards}
        else:
            params = {}

        if delete:
            return self.delete("/intern/index")
        elif selected_index:
            return self.post(f"/intern/index/{selected_index}", params=params, data={})
        else:
            return self.post("/intern/index", params=params, data={})
