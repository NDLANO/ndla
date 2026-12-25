from requests import Response

from .ApiClientBase import InternApiClientBase


class InternApiIndexClient(InternApiClientBase):
    def __init__(self, env: str, component_name: str, local_bind_port: int):
        InternApiClientBase.__init__(self, env, component_name, 80, local_bind_port)

    def delete_indexes(self) -> Response:
        return self.delete("/intern/index")
