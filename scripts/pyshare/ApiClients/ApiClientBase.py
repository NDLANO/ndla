import requests
import yaml
from sanction import Client, transport_headers

from ..ndla_settings import kong_config_file

class ApiClientBase:
    def __init__(self, env, consumer="import"):
        self.__client_secret = None
        self.__client_id = None
        self.__env = env
        if env == "local":
            self.__base_url = "http://proxy.ndla-local"
        elif env != "prod":
            self.__base_url = "https://{}.api.ndla.no".format(self.__env)
        else:
            self.__base_url = "https://api.ndla.no"

        #self.__get_client_secrets(consumer)
        self.__client_id = "swagger-client"
        self.__client_secret = "swagger-public-client-secret"
        self.__auth()

    def __get_client_secrets(self, consumer_name):
        with open(kong_config_file) as stream:
            yml = yaml.load(stream)
            consumer = yml["consumers"].get(consumer_name, None)
            if not consumer:
                raise ValueError("Failed to read consumer {}".format(consumer_name))

            self.__client_secret = consumer["client_secret"]
            self.__client_id = consumer["client_id"]

    def __auth(self):
        token_request_url = "{}/auth/tokens".format(self.__base_url)
        self.client = Client(token_endpoint = token_request_url,
                             resource_endpoint = self.__base_url,
                             client_id = self.__client_id,
                             client_secret = self.__client_secret,
                             token_transport = transport_headers)
        self.client.request_token(grant_type = 'client_credentials')

    def url(self, path):
        return "{}{}".format(self.__base_url, path)

    def get(self, path):
        return requests.get(self.url(path), headers={'Authorization': 'Bearer {}'.format(self.client.access_token)})

    def post(self, path, data):
        return requests.post(self.url(path), json=data, headers={'Authorization': 'Bearer {}'.format(self.client.access_token)})

    def put(self, path, data):
        return requests.put(self.url(path), json=data, headers={'Authorization': 'Bearer {}'.format(self.client.access_token)})