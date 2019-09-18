from locust import HttpLocust, TaskSet
import random
import string
import os

logfile = None

env = os.environ.get('NDLA_LOCUST_ENV', 'test')
if env != "prod":
    api_domain = f"https://{env}.api.ndla.no"
    frontend_domain = f"https://www.{env}.api.ndla.no"
else:
    api_domain = f"https://api.ndla.no"
    frontend_domain = f"https://www.api.ndla.no"


def ranstr(strlen):
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for i in range(strlen))


def index(l):
    l.client.get(
        f"{frontend_domain}/",
        headers={"Cache-control": "no-cache"}
    )


def search(l):
    # q = ranstr(10)
    q = "ViErEnApeKattFraFrontend"
    l.client.get(
        f"{frontend_domain}/search?page=1&query={q}",
        headers={"Cache-control": "no-cache"}
    )


def searchapi(l):
    q = "ViErEnApeKatt"
    l.client.get(
        f"{api_domain}/search-api/v1/search/?query={q}",
        headers={"Cache-control": "no-cache"}
    )

def get_article(l):
    l.client.get(
        f"{frontend_domain}/subjects/subject:20/topic:1:186732/topic:1:187167/topic:1:144277",
        headers={"Cache-control": "no-cache"}
    )

def write_res_log(resp):
    logfile.write("\n- fail: {}\n  time: {}".format(resp.status_code != 200, resp.elapsed))


def search_with_write_lapsed(l):
    q = "ViErEnApeKatt"
    with l.client.get(
            "/search-api/v1/search/?query={}".format(q),
            headers={"Cache-control": "no-cache"},
            catch_response=True
    ) as response:
        write_res_log(response)


class UserBehavior(TaskSet):
    tasks = {
        index: 3,
        get_article: 2,
        search: 1,
        searchapi: 1,
        search_with_write_lapsed: 0
    }

    def on_start(self):
        global logfile
        logfile = open('log.yaml', 'a')

    def on_stop(self):
        global logfile
        logfile.close()


class WebsiteUser(HttpLocust):
    host = api_domain
    task_set = UserBehavior
    min_wait = 0
    max_wait = 1
