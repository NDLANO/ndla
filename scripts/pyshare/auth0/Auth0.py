import json

import requests
import yaml


class Auth0(object):
    auth0_url = "https://ndla.eu.auth0.com/oauth/token"
    auth0_management_client_id = "EZoD4U2hXvBu5ckM20Cbw86AaTJSrROh"
    auth0_management_client_secret = "***REMOVED***"
    auth0_token = None

    def post(self, data):
        return requests.post(self.auth0_url, json=data)

    def get(self, url):
        return requests.get(url, headers={'Authorization': 'Bearer ' + self.auth0_token})

    def listconfig(self):
        token_response = self.post({"grant_type": "client_credentials",
                                    "client_id": self.auth0_management_client_id,
                                    "client_secret": self.auth0_management_client_secret,
                                    "audience": "https://ndla.eu.auth0.com/api/v2/"})

        if not token_response.status_code == 200:
            raise Exception("Error retrieving token from management API")

        self.auth0_token = token_response.json()["access_token"]

        clients_response = self.get("https://ndla.eu.auth0.com/api/v2/clients")

        x = clients_response.json()
        print json.dumps(x)

