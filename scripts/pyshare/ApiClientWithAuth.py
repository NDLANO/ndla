import requests
import datetime as dt
import http.cookiejar


class CookieBlocker(http.cookiejar.CookiePolicy):
    return_ok = set_ok = domain_return_ok = path_return_ok = lambda self, *args, **kwargs: False
    netscape = True
    rfc2965 = hide_cookie2 = False


class ApiClientWithAuth(object):
    __access_token = None
    base_url = None

    def __init__(self, auth0_base_url, client_id, client_secret, audience, base_url):
        self.auth0_base_url = auth0_base_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.audience = audience
        self.base_url = base_url
        self.session = requests.Session()
        self.session.cookies.set_policy(CookieBlocker())

        self.refresh_access_token()

    def set_session(self, session):
        self.session = session

    def refresh_access_token(self):
        token_response = self.session.post("{base_url}/oauth/token".format(base_url=self.auth0_base_url),
                                           json={"grant_type": "client_credentials",
                                                 "client_id": self.client_id,
                                                 "client_secret": self.client_secret,
                                                 "audience": self.audience})

        if not token_response.status_code == 200:
            raise Exception("Error retrieving authentication token. Received status {} and response {}"
                            .format(token_response.status_code, token_response.json()))

        self.__access_token = {
            "token": token_response.json()["access_token"],
            "expiration_date": dt.datetime.now() + dt.timedelta(seconds=int(token_response.json()["expires_in"])),
            "expires_after": token_response.json()["expires_in"]
        }

    def access_token(self):
        seconds_left = (self.__access_token['expiration_date'] - dt.datetime.now()).total_seconds()
        if seconds_left < self.__access_token['expires_after'] / 2:
            self.refresh_access_token()
        return self.__access_token['token']

    def post(self, path, data=None, timeout=None, params=None, files=None):
        return self.session.post(self.__url(path),
                                 headers={'Authorization': 'Bearer {}'.format(self.access_token())},
                                 json=data,
                                 timeout=timeout,
                                 params=params,
                                 files=files)

    def patch(self, path, data):
        return self.session.patch(self.__url(path),
                                  headers={'Authorization': 'Bearer {}'.format(self.access_token())},
                                  json=data)

    def get(self, path, params=None):
        return self.session.get(self.__url(path),
                                headers={'Authorization': 'Bearer {}'.format(self.access_token())},
                                params=params)

    def delete(self, path, data=None):
        return self.session.delete(self.__url(path),
                                   headers={'Authorization': 'Bearer {}'.format(self.access_token())},
                                   json=data)

    def put(self, path, data, timeout=None, params=None):
        return self.session.put(self.__url(path),
                                headers={'Authorization': 'Bearer {}'.format(self.access_token())},
                                json=data,
                                timeout=timeout,
                                params=params)

    def __url(self, url):
        return "{}{}".format(self.base_url, url)

    def _set_base_url(self, url):
        self.base_url = url
