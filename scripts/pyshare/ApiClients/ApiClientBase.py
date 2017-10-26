import requests
import yaml
from sanction import Client, transport_headers

from ..ndla_settings import kong_config_file
from ..ssh_utils import NDLASSHTunnel

class ApiClientBase:
    def __init__(self, env, consumer="import"):
        self.__client_secret = None
        self.__client_id = None
        self.__env = env
        if env == "local":
            self.__base_url = "http://api-gateway.ndla-local"
        elif env != "prod":
            self.__base_url = "https://{}.api.ndla.no".format(self.__env)
        else:
            self.__base_url = "https://api.ndla.no"

        self.__get_client_secrets(consumer)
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

    def __url(self, path):
        return "{}{}".format(self.__base_url, path)

    def get(self, path):
        return requests.get(self.__url(path), headers={'Authorization': 'Bearer {}'.format(self.client.access_token)})

    def post(self, path, data):
        return requests.post(self.__url(path), json=data, headers={'Authorization': 'Bearer {}'.format(self.client.access_token)})

    def put(self, path, data):
        return requests.put(self.__url(path), json=data, headers={'Authorization': 'Bearer {}'.format(self.client.access_token)})


class InternApiClientBase:
    def __init__(self, env, component_name, dest_port=80, local_port=30002):
        self.__env = env
        self.__port = dest_port if env != "local" else local_port

        if env != "local":
            self.__tunnel = NDLASSHTunnel(env, component_name, "localhost", self.__port)
            self.__tunnel_started = False
        else:
            self.__tunnel = None

    def __start_tunnel(self):
        self.__tunnel_started = True
        self.__tunnel.start()
        self.__port = self.__tunnel.local_bind_port

    def __enter__(self):
        if self.__tunnel:
            self.__start_tunnel()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.__tunnel:
            self.__tunnel.finish()

    def __url(self, path):
        return "http://localhost:{}{}".format(self.__port, path)

    def post(self, path, data, timeout=None):
        if self.__tunnel and not self.__tunnel_started:
            self.__start_tunnel()
        return requests.post(self.__url(path), json=data, timeout=timeout)

    def get(self, path, params=None):
        if self.__tunnel and not self.__tunnel_started:
            self.__start_tunnel()
        return requests.get(self.__url(path), params=params)
