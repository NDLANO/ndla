#!/usr/bin/env python3

import requests
import json
from ..ndla_utils import warning_message, info_message, milestone_message, error_message
from ..ndla_settings import \
    pact_broker_url, \
    pact_broker_username, \
    pact_broker_password, \
    pact_broker_writeusername, \
    pact_broker_writepassword, \
    travis_api_token

TRAVIS_API_HOST = "https://api.travis-ci.org"

travis_secrets = {
    "PACT_BROKER_URL": pact_broker_url,
    "PACT_BROKER_USERNAME": pact_broker_writeusername,
    "PACT_BROKER_PASSWORD": pact_broker_writepassword
}

auth_header = {"Authorization": "token {}".format(travis_api_token)}


class Travis:
    def __init__(self, args):
        self.args = args

    def start(self):
        self.update_travis_secrets()

    def complete(self):
        pass

    def get_travis_repos(self):
        res = requests.get("{}/owner/NDLANO/repos".format(TRAVIS_API_HOST),
                           params={"active": "true"},
                           headers={
                               "Travis-API-Version": "3",
                               "Content-Type": "application/json",
                               **auth_header
                           })

        response_body = res.json()

        if res.status_code == 200:
            if response_body['@pagination']['limit'] < response_body['@pagination']['count']:
                warning_message("More than one page of repositories exists, but not received...")
            return response_body['repositories']
        else:
            error_message("Could not fetch active repositories from travis, got status code: '{}' and body: '{}'..."
                          .format(res.status_code, response_body))
            return response_body

    def delete_secret(self, repo_id, secret_id):
        res = requests.delete("{}/settings/env_vars/{}".format(TRAVIS_API_HOST, secret_id),
                              params={"repository_id": repo_id},
                              headers=auth_header)

        if res.status_code == 404:
            warning_message("\tSecret with secret id '{}' does not exist, failed to delete.".format(secret_id))
        elif res.status_code != 200:
            error_message("\tUnknown error when deleting secret with id '{}'".format(secret_id))
        else:
            info_message("\tSuccessfully deleted secret with id '{}'".format(secret_id))

    # TODO: Dokumenter at dette scriptet må kjøres når nye repoer skal kjøre pact

    def add_secret(self, repo_id: int, secret_name: str, secret_value: str, public: bool = False):
        data = {
            "env_var": {
                "name": secret_name,
                "value": secret_value,
                "public": public
            }
        }
        res = requests.post("{}/settings/env_vars".format(TRAVIS_API_HOST),
                            params={"repository_id": repo_id},
                            headers=auth_header,
                            data=json.dumps(data))

        if res.status_code != 200:
            error_message(
                "\tCould not add secret '{}' to repo with id '{}', got status code '{}' and body '{}'".format(
                    secret_name,
                    repo_id,
                    res.status_code,
                    res.text))
        else:
            info_message(
                "\tSuccessfully added secret '{}' to repo with id '{}'".format(secret_name, repo_id))

    def get_repo_secrets(self, repo_id):
        res = requests.get("{}/settings/env_vars".format(TRAVIS_API_HOST),
                           params={"repository_id": repo_id},
                           headers=auth_header)
        if res.status_code == 200:
            return res.json()['env_vars']
        else:
            error_message(
                "Could not fetch secrets for {}, got status code '{}' with body '{}'".format(repo_id,
                                                                                             res.status_code,
                                                                                             res.text))
            return []

    def update_repo_secrets(self, repo):
        repo_id = repo['id']

        milestone_message("Deleting existing secrets from travis for {}...".format(repo['name']))
        existing_secrets = self.get_repo_secrets(repo_id)
        for secret in existing_secrets:
            if secret["name"] in travis_secrets:
                self.delete_secret(repo_id, secret['id'])

        milestone_message("Adding secrets to travis for {}...".format(repo['name']))
        for sname, svalue in travis_secrets.items():
            self.add_secret(repo_id, sname, svalue, False)

    def update_travis_secrets(self):
        repos = self.get_travis_repos()
        for repo in repos:
            self.update_repo_secrets(repo)
