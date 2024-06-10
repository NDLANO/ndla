from locust import HttpLocust, TaskSet, between  # type: ignore
import random
import string
import os
from typing import TextIO, Any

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
        logfile.write(
            "\n- fail: {}\n  time: {}".format(resp.status_code != 200, resp.elapsed)
        )


def search_with_write_lapsed(locust: Any) -> None:
    q = "ViErEnApeKatt"
    with locust.client.get(
        "/search-api/v1/search/?query={}".format(q),
        headers={"Cache-control": "no-cache"},
        catch_response=True,
    ) as response:
        write_res_log(response)


def image_search_with_write_lapsed(locust: Any) -> None:
    q = "ViErEnApeKatt"
    with locust.client.get(
        "/image-api/v2/images/?query={}".format(q),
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
    tasks: dict = {  # type: ignore
        index: 0,
        get_article: 0,
        search: 0,
        searchapi: 0,
        search_with_write_lapsed: 0,
        image_search_with_write_lapsed: 1,
        image_fetching_with_write_lapsed: 1,
        imagemeta_fetching_with_write_lapsed: 1,
    }

    def on_start(self) -> None:
        global logfile
        logfile = open("log.yaml", "a")

    def on_stop(self) -> None:
        global logfile
        if logfile:
            logfile.close()


class WebsiteUser(HttpLocust):
    host = api_domain
    task_set = UserBehavior
    wait_time = between(0, 1)  # type: ignore
