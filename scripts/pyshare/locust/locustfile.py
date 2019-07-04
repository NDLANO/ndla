from locust import HttpLocust, TaskSet
import random
import string
import resource
print(resource.getrlimit(resource.RLIMIT_NOFILE))
resource.setrlimit(resource.RLIMIT_NOFILE, (999999, 999999))
print(resource.getrlimit(resource.RLIMIT_NOFILE))

logfile = None

env = "test"
api_domain = f"https://{env}.api.ndla.no"
frontend_domain = f"https://www.{env}.api.ndla.no"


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
        index: 2,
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
