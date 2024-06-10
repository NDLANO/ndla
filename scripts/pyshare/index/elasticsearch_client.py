import http.client
from typing import Any

import requests
from requests import Response


class Elasticsearch:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        http.client._MAXHEADERS = 1000  # type: ignore

    def put_settings(self, idx_name: str, settings: dict[Any, Any]) -> Response:
        url = f"http://{self.host}:{self.port}/{idx_name}/_settings"
        response = requests.put(url, json=settings)
        return response

    def list_indices(self) -> Response:
        url = f"http://{self.host}:{self.port}/_cat/indices"
        response = requests.get(url, params={"format": "json"})
        return response
