from locust import HttpLocust, TaskSet
import random
import string

logfile = None


def ranstr(strlen):
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for i in range(strlen))


def index(l):
    # q = ranstr(10)
    l.client.get(
        "/",
        headers={"Cache-control": "no-cache"}
    )


def search(l):
    # q = ranstr(10)
    q = "ViErEnApeKatt"
    l.client.get(
        "/search?page=1&query={}".format(q),
        headers={"Cache-control": "no-cache"}
    )


def searchapi(l):
    q = "ViErEnApeKatt"
    l.client.get(
        "/search-api/v1/search/?query={}".format(q),
        headers={"Cache-control": "no-cache"}
    )


def write_res_log(resp):
    logfile.write("\n- fail: {}\n  time: {}".format(resp.status_code != 200, resp.elapsed))


def caught(l):
    with l.client.get(
            "/",
            headers={"Cache-control": "no-cache"},
            catch_response=True
    ) as response:
        if response.status_code != 200:
            print("yolo")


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
        caught: 0,
        search_with_write_lapsed: 0
    }

    def on_start(self):
        global logfile
        logfile = open('log.yaml', 'a')

    def on_stop(self):
        global logfile
        logfile.close()


class WebsiteUser(HttpLocust):
    task_set = UserBehavior
    min_wait = 0
    max_wait = 1
