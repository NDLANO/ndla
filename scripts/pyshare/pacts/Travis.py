#!/usr/bin/env python3

import json

import requests

from .PactCommand import PactCommand
from .. import ndla_settings as settings
from ..ndla_utils import warning_message, info_message, milestone_message, error_message

TRAVIS_API_HOST = "https://api.travis-ci.com"

travis_secrets = {
    "TRAVIS_RELEASE_GITHUB_TOKEN": settings.github_token_for_travis_release,
    "PACT_BROKER_URL": settings.pact_broker_url,
    "PACT_BROKER_USERNAME": settings.pact_broker_writeusername,
    "PACT_BROKER_PASSWORD": settings.pact_broker_writepassword,
    "AWS_DEFAULT_REGION": "eu-west-1",
    "AWS_ACCESS_KEY_ID": settings.travis_aws_release_client_id,
    "AWS_SECRET_ACCESS_KEY": settings.travis_aws_release_client_secret,
    "NDLA_RELEASES": settings.nexus_releases,
    "DOCKER_HUB_USERNAME": settings.dockerhub_username,
    "DOCKER_HUB_PASSWORD": settings.dockerhub_travis_token
}

auth_header = {"Authorization": f"token {settings.travis_api_token}", "Travis-API-Version": "3"}


class Travis(PactCommand):

    def start(self):
        self.update_travis_secrets()

    def get_travis_repos(self):
        res = requests.get("{}/owner/NDLANO/repos".format(TRAVIS_API_HOST),
                           params={"active": "true"},
                           headers={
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
        res = requests.delete(f"{TRAVIS_API_HOST}/repo/{repo_id}/env_var/{secret_id}", headers=auth_header)

        if res.status_code == 404:
            warning_message("\tSecret with secret id '{}' does not exist, failed to delete.".format(secret_id))
        elif res.status_code not in range(200, 300):
            error_message("\tUnknown error when deleting secret with id '{}'".format(secret_id))
        else:
            info_message("\tSuccessfully deleted secret with id '{}'".format(secret_id))

    def add_secret(self, repo_id: int, secret_name: str, secret_value: str, public: bool = False):
        data = {
            "env_var.name": secret_name,
            "env_var.value": secret_value,
            "env_var.public": public
        }
        res = requests.post(f"{TRAVIS_API_HOST}/repo/{repo_id}/env_vars",
                            params={"repository_id": repo_id},
                            headers={**auth_header, "Content-Type": "application/json"},
                            data=json.dumps(data))

        if res.status_code not in range(200, 300):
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
        res = requests.get(f"{TRAVIS_API_HOST}/repo/{repo_id}/env_vars",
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
