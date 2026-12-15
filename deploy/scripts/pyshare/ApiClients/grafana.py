import textwrap

import requests
import datetime

from ..ndla_settings import grafana_username, grafana_password, production_environment
from ..ndla_utils import warning_message


def _get_grafana_host(env: str) -> str:
    if env == production_environment:
        return "grafana.ndla.no"
    return f"grafana.{env}.ndla.no"


class GrafanaApiClient:
    def __init__(self, env: str):
        host = _get_grafana_host(env)
        self.env = env
        self.url = f"https://{host}/api"

        self.username = grafana_username
        self.password = grafana_password

    def post_annotation(self, text: str, tags: list[str]) -> requests.Response | None:
        if self.env.startswith("k3d-"):
            warning_message(
                f"Not posting annotation to grafana in k3d environment ({self.env})"
            )
            return None
        dt = datetime.datetime.now()
        milliseconds = int(round(dt.timestamp() * 1000))
        data = {"text": text, "tags": tags, "time": milliseconds}

        res = requests.post(
            self.url + "/annotations",
            json=data,
            auth=(self.username, self.password),
        )

        if res.status_code != 200:
            warning_message("Could not post annotation to grafana:")
            warning_message(textwrap.indent(res.text, "  "))

        return res
