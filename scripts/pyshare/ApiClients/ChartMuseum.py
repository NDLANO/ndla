from typing import Any, cast

import requests
from requests.auth import HTTPBasicAuth
from ..Secrets import Secrets
from ..helm import get_branch_from_chart


class ChartMuseum:
    secrets = None
    host = "charts.test.api.ndla.no"
    base_url = f"https://{host}"

    def __init__(self) -> None:
        secret_file = "ndla-chartmuseum.secrets.yml"
        secrets = Secrets().get_secrets_for(secret_file, "test")
        self.username = secrets["BASIC_AUTH_USERNAME"]
        self.password = secrets["BASIC_AUTH_PASSWORD"]

    def get_charts(self, name: str) -> list[dict[Any, Any]]:
        res = requests.get(
            f"{self.base_url}/api/charts/{name}",
            auth=HTTPBasicAuth(self.username, self.password),
        )
        if res.status_code == 200:
            charts = res.json()
            return cast(list[dict[Any, Any]], charts)
        return []

    def get_latest_master_chart(self, name: str) -> dict[Any, Any] | None:
        charts = self.get_charts(name)
        for chart in charts:
            chart_branch = get_branch_from_chart(chart)
            if chart_branch == "master":
                return chart
        return None

    def get_latest_chart(self, name: str) -> dict[Any, Any] | None:
        charts = self.get_charts(name)
        if len(charts) < 1:
            return None
        return charts[0]
