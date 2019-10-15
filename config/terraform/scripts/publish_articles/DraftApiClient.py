# coding=utf-8
import requests
import os

draft_api_host = os.environ.get("DRAFT_API_HOST", "draft-api.ndla-local")
env = os.environ.get("NDLA_ENVIRONMENT")
auth0_host = {
    'prod': 'ndla.eu.auth0.com',
    'ff': 'ndla.eu.auth0.com',
    'staging': 'ndla-staging.eu.auth0.com',
}.get(env, 'ndla-test.eu.auth0.com')


class DraftApiClient:
    def __init__(self, client_id, client_secret, audience):
        self.client_id = client_id
        self.client_secret = client_secret
        self.audience = audience

        self.access_token = self.__get_new_access_token()

    @staticmethod
    def __url(path):
        return "http://{}{}".format(draft_api_host, path)

    def __get_ids_with_status(self, status):
        resp = requests.get(self.__url("/intern/ids"), params={"status": status},
                            headers={"Authorization": "Bearer {}".format(self.access_token)})
        if resp.status_code != 200:
            return {
                "code": "error",
                "message": "Failed to fetch article ids: {} {}. Response from server was '{}'".format(resp.status_code,
                                                                                                      resp.url,
                                                                                                      resp.text)
            }
        return resp.json()

    def update_status(self, id, status):
        headers = {"Authorization": "Bearer {}".format(self.access_token)}
        resp = requests.put(self.__url("/draft-api/v1/drafts/{id}/status/{status}".format(id=id, status=status)),
                            headers=headers)
        if resp.status_code != 200:
            return {
                "code": "error",
                "message": "Failed to update article status {} {}. Response from server was '{}'".format(
                    resp.status_code, resp.url, resp.text)
            }
        return resp.json()

    def change_status_on_articles(self, current_status, target_status):
        print("Changing status on articles with '{}' to '{}'".format(current_status, target_status))
        queued_articles = self.__get_ids_with_status(current_status)
        if "code" in queued_articles and queued_articles["code"] == "error":
            return [], [queued_articles.get("message", "... not sure what happened here")]

        succeeded, failed = [], []
        for qid in queued_articles:
            resp = self.update_status(qid["articleId"], target_status)
            if "code" in resp and resp["code"] == "error":
                failed.append(resp["message"])
            else:
                succeeded.append(resp)
        return succeeded, failed

    def __get_new_access_token(self):

        token_response = requests.post(
            "https://{}/oauth/token".format(auth0_host),
            json={"grant_type": "client_credentials",
                  "client_id": self.client_id,
                  "client_secret": self.client_secret,
                  "audience": self.audience})

        if not token_response.status_code == 200:
            raise Exception("Error retrieving authentication token. Received status {} and response {}".format(
                token_response.status_code, token_response.json()))
        return token_response.json()["access_token"]
