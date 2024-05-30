import requests
import http.client


class Elasticsearch:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        http.client._MAXHEADERS = 1000  # type: ignore

    def put_settings(self, idx_name, settings):
        url = f"http://{self.host}:{self.port}/{idx_name}/_settings"
        response = requests.put(url, json=settings)
        return response

    def list_indices(self):
        url = f"http://{self.host}:{self.port}/_cat/indices"
        response = requests.get(url, params={"format": "json"})
        return response
