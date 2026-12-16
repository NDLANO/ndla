import datetime as dt
from typing import Any, cast

import requests
from requests import Response

from .. import ndla_settings
from ..exceptions import NdlaError


class BrightcoveApiClient:
    def __init__(self) -> None:
        self.__base_url = (
            f"https://cms.api.brightcove.com/v1/accounts/"
            f"{ndla_settings.ndla_brightcove_account_id}/videos/"
        )
        self.__expires_at = dt.datetime.now()

    def __renew_token(self) -> None:
        params = {
            "client_id": ndla_settings.brightcove_api_client_id,
            "client_secret": ndla_settings.brightcove_api_client_secret,
            "grant_type": "client_credentials",
        }
        seconds_left = (self.__expires_at - dt.datetime.now()).total_seconds()
        if seconds_left < 20:
            resp = requests.post(
                "https://oauth.brightcove.com/v4/access_token", params=params
            )
            if resp.status_code != 200:
                raise NdlaError("Failed to renew brightcove access token!")
            self.__expires_at = dt.datetime.now() + dt.timedelta(
                seconds=int(resp.json()["expires_in"])
            )
            self.access_token = resp.json().get("access_token")

    def __get(self, path: str) -> Response:
        self.__renew_token()
        return requests.get(
            self.__base_url + path,
            headers={"Authorization": f"Bearer {self.access_token}"},
        )

    def __patch(self, path: str, body: Any) -> Response:
        url = self.__base_url + path
        self.__renew_token()
        return requests.patch(
            url, data=body, headers={"Authorization": f"Bearer {self.access_token}"}
        )

    def get_video_meta(self, id: str) -> dict[Any, Any] | None:
        meta = self.__get(id)
        if meta.status_code != 200:
            return None
        return cast(dict[Any, Any], meta.json())

    def patch_video_with_body(self, id: str, body: Any) -> Response:
        return self.__patch(id, body)
