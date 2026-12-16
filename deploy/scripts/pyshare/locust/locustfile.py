import json
import os
import random
import string
from typing import Any, ClassVar, TextIO

from locust import HttpUser, TaskSet, between

logfile: TextIO | None = None

env = os.environ.get("NDLA_LOCUST_ENV", "test")
if env != "prod":
    api_domain = f"https://{env}.api.ndla.no"
    frontend_domain = f"https://www.{env}.api.ndla.no"
else:
    api_domain = "https://api.ndla.no"
    frontend_domain = "https://www.api.ndla.no"


def ranstr(strlen: int) -> str:
    letters = string.ascii_lowercase
    return "".join(random.choice(letters) for i in range(strlen))


def index(locust: Any) -> None:
    locust.client.get(f"{frontend_domain}/", headers={"Cache-control": "no-cache"})


gql_query = """
query resourcePage {
  article(id: "1337") {
		id
		title
		content
	}
}
"""


object_body = [
    {
        "operationName": "resourcePage",
        "variables": {
            "subjectId": "urn:subject:1:6c28a8a2-2291-49d6-aeb9-48315063ab4c",
            "topicId": "urn:topic:6225b0c6-71af-4f99-a8c5-745c6a8a4def",
            "resourceId": "urn:resource:1:100715",
            "transformArgs": {
                "subjectId": "urn:subject:1:6c28a8a2-2291-49d6-aeb9-48315063ab4c"
            },
        },
        "query": gql_query,
    }
]
body = json.dumps(object_body)


def graphql_article_page(locust: Any) -> None:
    res = locust.client.post(
        f"{api_domain}/graphql-api/graphql",
        headers={
            "Cache-control": "no-cache",
            "content-type": "application/json",
            "X-Correlation-ID": "LOCUST-BENCH",
        },
        data=body,
    )

    if res.status_code != 200:
        print(res.text)


def search(locust: Any) -> None:
    # q = ranstr(10)
    q = "ViErEnApeKattFraFrontend"
    locust.client.get(
        f"{frontend_domain}/search?page=1&query={q}",
        headers={"Cache-control": "no-cache"},
    )


def searchapi(locust: Any) -> None:
    q = "ViErEnApeKatt"
    locust.client.get(
        f"{api_domain}/search-api/v1/search/?query={q}",
        headers={"Cache-control": "no-cache"},
    )


def get_article(locst: Any) -> None:
    locst.client.get(
        f"{frontend_domain}/subjects/subject:20/topic:1:186732/topic:1:187167/topic:1:144277",
        headers={"Cache-control": "no-cache"},
    )


def write_res_log(resp: Any) -> None:
    if logfile:
        logfile.write(f"\n- fail: {resp.status_code != 200}\n  time: {resp.elapsed}")


def search_with_write_lapsed(locust: Any) -> None:
    q = "ViErEnApeKatt"
    with locust.client.get(
        f"/search-api/v1/search/?query={q}",
        headers={"Cache-control": "no-cache"},
        catch_response=True,
    ) as response:
        write_res_log(response)


def image_search_with_write_lapsed(locust: Any) -> None:
    q = "ViErEnApeKatt"
    with locust.client.get(
        f"/image-api/v2/images/?query={q}",
        headers={"Cache-control": "no-cache"},
        catch_response=True,
    ) as response:
        write_res_log(response)


def imagemeta_fetching_with_write_lapsed(locust: Any) -> None:
    id_to_fetch = 10445
    with locust.client.get(
        f"/image-api/v2/images/{id_to_fetch}",
        headers={"Cache-control": "no-cache"},
        catch_response=True,
    ) as response:
        write_res_log(response)


def image_fetching_with_write_lapsed(locust: Any) -> None:
    id_to_fetch = 10445
    with locust.client.get(
        f"/image-api/raw/id/{id_to_fetch}?width=400",
        headers={"Cache-control": "no-cache"},
        catch_response=True,
    ) as response:
        write_res_log(response)


class UserBehavior(TaskSet):
    tasks: ClassVar[dict[Any, int]] = {  # type: ignore
        index: 0,
        get_article: 0,
        graphql_article_page: 1,
        search: 0,
        searchapi: 0,
        search_with_write_lapsed: 0,
        image_search_with_write_lapsed: 0,
        image_fetching_with_write_lapsed: 0,
        imagemeta_fetching_with_write_lapsed: 0,
    }

    def on_start(self) -> None:
        global logfile
        logfile = open("log.yaml", "a")  # noqa: SIM115 - closed in on_stop

    def on_stop(self) -> None:
        if logfile:
            logfile.close()


class WebsiteUser(HttpUser):
    host = api_domain
    tasks: ClassVar[list[Any]] = [UserBehavior]  # type: ignore
    wait_time = between(0, 1)  # type: ignore
