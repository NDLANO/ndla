from .ApiClientBase import InternApiClientBase


class InternApiIndexClient(InternApiClientBase):
    def __init__(self, env, component_name, local_bind_port):
        InternApiClientBase.__init__(self, env, component_name, 80, local_bind_port)

    def index(self, delete=False):
        if delete:
            return self.delete("/intern/index")
        else:
            return self.post("/intern/index", data={})
