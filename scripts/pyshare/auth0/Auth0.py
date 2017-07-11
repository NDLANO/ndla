import requests


class Auth0:
#    auth0_management_client_id = "EZoD4U2hXvBu5ckM20Cbw86AaTJSrROh"
#    auth0_management_client_secret = "***REMOVED***"
    auth0_management_client_id = "xBGWVPwuWKo9U33FqsiswaB6XitQXc8P"
    auth0_management_client_secret = "***REMOVED***"
    auth0_token = None

    def __init__(self):
        self.__get_token()

    def __get_token(self):
        token_response = self.post_without_auth("oauth/token", {"grant_type": "client_credentials",
                                                                "client_id": self.auth0_management_client_id,
                                                                "client_secret": self.auth0_management_client_secret,
                                                                "audience": "https://ndla.eu.auth0.com/api/v2/"})
        if not token_response.status_code == 200:
            raise Exception("Error retrieving token from management API. Received status {} and response {}".format(token_response.status_code, token_response.json()))
        self.auth0_token = token_response.json()["access_token"]

    def post_without_auth(self, path, data):
        return requests.post(self.__auth0_url(path), json=data)

    def post(self, path, data):
        return requests.post(self.__auth0_url(path), headers={'Authorization': 'Bearer {}'.format(self.auth0_token)}, json=data)

    def patch(self, path, data):
        return requests.patch(self.__auth0_url(path), headers={'Authorization': 'Bearer {}'.format(self.auth0_token)}, json=data)

    def get(self, path):
        return requests.get(self.__auth0_url(path), headers={'Authorization': 'Bearer {}'.format(self.auth0_token)})

    def delete(self, path):
        return requests.delete(self.__auth0_url(path), headers={'Authorization': 'Bearer {}'.format(self.auth0_token)})

    @staticmethod
    def __auth0_url(url):
        return "https://ndla.eu.auth0.com/{}".format(url)
