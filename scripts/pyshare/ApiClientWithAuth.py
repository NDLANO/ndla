from typing import Any, cast
from urllib.request import Request

import requests
import datetime as dt
from http.cookiejar import CookiePolicy, Cookie

from requests import Response, Session


class CookieBlocker(CookiePolicy):
    def return_ok(self, cookie: Cookie, request: Request) -> bool:
        return False

    def set_ok(self, cookie: Cookie, request: Request) -> bool:
        return False

    def domain_return_ok(self, domain: str, request: Request) -> bool:
        return False

    def path_return_ok(self, path: str, request: Request) -> bool:
        return False

    netscape = True
    rfc2965 = False
    hide_cookie2 = False


class ApiClientWithAuth(object):
    base_url: str | None = None

    def __init__(
        self,
        auth0_base_url: str,
        client_id: str,
        client_secret: str,
        audience: str,
        base_url: str,
    ):
        self.auth0_base_url = auth0_base_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.audience = audience
        self.base_url = base_url
        self.session = requests.Session()
        self.session.cookies.set_policy(CookieBlocker())

        self.refresh_access_token()

    def set_session(self, session: Session) -> None:
        self.session = session

    def refresh_access_token(self) -> None:
        token_response = self.session.post(
            "{base_url}/oauth/token".format(base_url=self.auth0_base_url),
            json={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "audience": self.audience,
            },
        )

        if not token_response.status_code == 200:
            raise Exception(
                "Error retrieving authentication token. Received status {} and response {}".format(
                    token_response.status_code, token_response.json()
                )
            )

        self.__access_token: dict[str, Any] = {
            "token": token_response.json()["access_token"],
            "expiration_date": dt.datetime.now()
            + dt.timedelta(seconds=int(token_response.json()["expires_in"])),
            "expires_after": token_response.json()["expires_in"],
        }

    def access_token(self) -> str:
        seconds_left = (
            self.__access_token["expiration_date"] - dt.datetime.now()
        ).total_seconds()
        if seconds_left < self.__access_token["expires_after"] / 2:
            self.refresh_access_token()
        return cast(str, self.__access_token["token"])

    def post(
        self,
        path: str,
        data: dict[Any, Any] | None = None,
        timeout: float | int | None = None,
        params: dict[Any, Any] | None = None,
        headers: dict[str, str] = {},
        files: Any | None = None,
    ) -> Response:
        headers["Authorization"] = "Bearer {}".format(self.access_token())
        return self.session.post(
            self.__url(path),
            headers=headers,
            json=data,
            timeout=timeout,
            params=params,
            files=files,
        )

    def patch(
        self, path: str, data: dict[Any, Any] | None, headers: dict[str, str] = {}
    ) -> Response:
        headers["Authorization"] = "Bearer {}".format(self.access_token())
        return self.session.patch(
            self.__url(path),
            headers=headers,
            json=data,
        )

    def get(
        self,
        path: str,
        params: dict[Any, Any] | None = None,
        headers: dict[str, str] = {},
    ) -> Response:
        headers["Authorization"] = "Bearer {}".format(self.access_token())
        return self.session.get(
            self.__url(path),
            headers=headers,
            params=params,
        )

    def delete(
        self,
        path: str,
        data: dict[Any, Any] | None = None,
        headers: dict[str, str] = {},
    ) -> Response:
        headers["Authorization"] = "Bearer {}".format(self.access_token())
        return self.session.delete(
            self.__url(path),
            headers=headers,
            json=data,
        )

    def put(
        self,
        path: str,
        data: dict[Any, Any],
        timeout: int | float | None = None,
        params: dict[Any, Any] | None = None,
        headers: dict[str, str] = {},
    ) -> Response:
        headers["Authorization"] = "Bearer {}".format(self.access_token())
        return self.session.put(
            self.__url(path),
            headers=headers,
            json=data,
            timeout=timeout,
            params=params,
        )

    def __url(self, url: str) -> str:
        return "{}{}".format(self.base_url, url)

    def _set_base_url(self, url: str) -> None:
        self.base_url = url
