#!/usr/bin/env python3

from ..ndla_settings import pact_broker_url, pact_broker_username, pact_broker_password, pact_broker_writeusername, \
    pact_broker_writepassword, travis_api_token
from ..ndla_utils import warning_message, info_message, milestone_message, error_message
import requests
import json
from requests.auth import HTTPBasicAuth

read_auth = HTTPBasicAuth(pact_broker_username,
                          pact_broker_password)
write_auth = HTTPBasicAuth(pact_broker_writeusername,
                           pact_broker_writepassword)


class Webhooks:
    def __init__(self, args):
        self.args = args

    def start(self):
        self.update_webhooks()

    def complete(self):
        pass

    def make_webhook_body(self):
        body = {
            "events": [{
                "name": "contract_content_changed"
            }],
            "request": {
                "method": "POST",
                "url": "https://api.travis-ci.org/repo/NDLANO%2F${pactbroker.providerName}/requests",
                "headers": {
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "Travis-API-Version": "3",
                    "Authorization": "token {}".format(travis_api_token)
                },
                "body": {
                    "request": {
                        "branch": "cdc"
                    }
                }
            }
        }
        return json.dumps(body)

    def update_global_webhook(self):
        body = self.make_webhook_body()
        response = requests.post("{}/webhooks".format(pact_broker_url),
                                 auth=write_auth,
                                 headers={"Content-Type": "application/json"},
                                 data=body)
        if response.status_code == 201:
            milestone_message("Created hook '{}'".format(response.json()['_links']['self']['title']))
        else:
            try:
                err_body = json.dumps(response.json(), indent=2)
            except json.decoder.JSONDecodeError:
                err_body = response.text
            error_message(
                "Could not create global hook, got status code: {} with body: '{}'".format(response.status_code,
                                                                                           err_body))
        return response

    def get_webhooks(self):
        response = requests.get("{}/webhooks".format(pact_broker_url), auth=read_auth)

        if response.status_code != 200:
            raise Exception("Could not fetch webhooks, got status code: {}".format(response.status_code))

        return response.json()["_links"]['pb:webhooks']

    def delete_webhooks(self, hooks):
        codes = []
        for hook in hooks:
            info_message("Deleting pact webhook '{}'".format(hook["href"]))
            response = requests.delete(hook["href"], auth=write_auth)
            codes.append(response.status_code)
        return len(list(filter(lambda x: x != 204, codes))) == 0

    def delete_all_webhooks(self):
        info_message("Deleting all webhooks...")
        hooks = self.get_webhooks()
        self.delete_webhooks(hooks)

    def update_webhooks(self):
        self.delete_all_webhooks()
        self.update_global_webhook()
