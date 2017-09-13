import os
import subprocess

import requests

from ..ndla_utils import cd, error_message
from .. import ndla_settings as settings


class Auth0:
    secrets = None
    auth0_token = None

    def __init__(self):
        self.__read_secrets()
        self.__get_token()

    def __get_token(self):
        token_response = self.post_without_auth("oauth/token", {"grant_type": "client_credentials",
                                                                "client_id": self.secrets["AUTH0_MANAGEMENT_CLIENT_ID"],
                                                                "client_secret": self.secrets["AUTH0_MANAGEMENT_CLIENT_SECRET"],
                                                                "audience": "https://ndla.eu.auth0.com/api/v2/"})
        if not token_response.status_code == 200:
            raise Exception("Error retrieving token from management API. Received status {} and response {}".format(token_response.status_code, token_response.json()))
        self.auth0_token = token_response.json()["access_token"]

    def __read_secrets(self):
        filepath = "scripts/pyshare/auth0/auth0_management_secrets.env"
        with cd(settings.ndla_deploy_path):
            try:
                content = subprocess.check_output("blackbox_cat {}".format(filepath), shell=True, stderr=open(os.devnull, 'w'), close_fds=True)
            except subprocess.CalledProcessError as e:
                error_message("Got error when trying to access blackbox. You have it installed? (see the Secrets section of ReadMe.md for details)")
                raise e
        self.secrets = dict(item.split("=") for item in content.splitlines())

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
