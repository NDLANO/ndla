import requests


class ApiClientWithAuth(object):
    access_token = None
    base_url = None

    def __init__(self, client_id, client_secret, audience, base_url):
        token_response = requests.post("https://ndla.eu.auth0.com/oauth/token", json={"grant_type": "client_credentials",
                                                                                      "client_id": client_id,
                                                                                      "client_secret": client_secret,
                                                                                      "audience": audience})
        if not token_response.status_code == 200:
            raise Exception("Error retrieving authentication token. Received status {} and response {}".format(token_response.status_code, token_response.json()))
        self.access_token = token_response.json()["access_token"]
        self.base_url = base_url

    def post(self, path, data, timeout=None):
        return requests.post(self.__url(path), headers={'Authorization': 'Bearer {}'.format(self.access_token)}, json=data, timeout=timeout)

    def patch(self, path, data):
        return requests.patch(self.__url(path), headers={'Authorization': 'Bearer {}'.format(self.access_token)}, json=data)

    def get(self, path, params=None):
        return requests.get(self.__url(path), headers={'Authorization': 'Bearer {}'.format(self.access_token)}, params=params)

    def delete(self, path):
        return requests.delete(self.__url(path), headers={'Authorization': 'Bearer {}'.format(self.access_token)})

    def put(self, path, data):
        return requests.put(self.__url(path), headers={'Authorization': 'Bearer {}'.format(self.access_token)}, json=data)

    def __url(self, url):
        return "{}{}".format(self.base_url, url)

    def _set_base_url(self, url):
        self.base_url = url
