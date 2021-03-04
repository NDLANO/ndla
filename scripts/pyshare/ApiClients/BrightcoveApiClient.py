import requests
from .. import ndla_settings


class BrightcoveApiClient:
    def __init__(self):
        self.__renew_token()
        self.__base_url = f'https://cms.api.brightcove.com/v1/accounts/' \
                          f'{ndla_settings.ndla_brightcove_account_id}/videos/ '

    def __renew_token(self):
        params = {
            "client_id": ndla_settings.brightcove_api_client_id,
            "client_secret": ndla_settings.brightcove_api_client_secret,
            "grant_type": "client_credentials"
        }
        resp = requests.post("https://oauth.brightcove.com/v4/access_token", params=params)
        if resp.status_code != 200:
            raise Exception("Failed to renew brightcove access token!")
        self.access_token = resp.json().get("access_token")

    def __get(self, path):
        return requests.get(self.__base_url + path,
                            headers={'Authorization': f'Bearer {self.access_token}'})

    def __patch(self, path, body):
        url = self.__base_url + path
        return requests.patch(url,
                              data=body,
                              headers={'Authorization': f'Bearer {self.access_token}'})

    def get_video_meta(self, id):
        meta = self.__get(id)
        if meta.status_code != 200:
            return None
        return meta.json()

    def patch_video_with_body(self, id, body):
        return self.__patch(id, body)
