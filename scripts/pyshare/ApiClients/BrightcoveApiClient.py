import requests
from .. import ndla_settings

class BrightcoveApiClient:
    def __init__(self):
        self.__renew_token()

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
        return requests.get("https://cms.api.brightcove.com/v1/accounts/{}{}".format(ndla_settings.ndla_brightcove_account_id, path),
                            headers={'Authorization': 'Bearer {}'.format(self.access_token)})

    def get_video_meta(self, id):
        meta = self.__get("/videos/{}".format(id))
        if meta.status_code != 200:
            return None
        return meta.json()