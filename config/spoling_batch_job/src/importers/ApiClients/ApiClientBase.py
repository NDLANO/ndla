from ApiClientWithAuth import ApiClientWithAuth
from ..settings import auth_client_id, auth_client_secret

class ApiClientBase(ApiClientWithAuth):
    def __init__(self):
        host = "api-gateway.ndla-local"
        ApiClientWithAuth.__init__(self, auth_client_id, auth_client_secret, "ndla_system", base_url)


class InternApiClientBase(ApiClientWithAuth):
    def __init__(self, host):
        ApiClientWithAuth.__init__(self, auth_client_id, auth_client_secret, "ndla_system", host)

