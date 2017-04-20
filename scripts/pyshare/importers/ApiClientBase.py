from IPython import embed
from sanction import Client, transport_headers
import requests

class ApiClientBase:
    def __init__(self, env):
        self.__env = env
        if env == "local":
            self.__base_url = "http://proxy.ndla-local"
        elif env != "prod":
            self.__base_url = "https://{}.api.ndla.no".format(self.__env)
        else:
            self.__base_url = "https://api.ndla.no"

        self.__auth()

    def __auth(self):
        token_request_url = "{}/auth/tokens".format(self.__base_url)
        client_id = "swagger-client"
        client_secret = "swagger-public-client-secret"

        self.client = Client(token_endpoint = token_request_url,
                             resource_endpoint = self.__base_url,
                             client_id = client_id,
                             client_secret = client_secret,
                             token_transport = transport_headers)
        self.client.request_token(grant_type = 'client_credentials')

    def url(self, path):
        return "{}{}".format(self.__base_url, path)

    def post(self, path, data):
        return requests.post(self.url(path), json=data, headers={'Authorization': 'Bearer {}'.format(self.client.access_token)})

    def put(self, path, data):
        return requests.put(self.url(path), json=data, headers={'Authorization': 'Bearer {}'.format(self.client.access_token)})
