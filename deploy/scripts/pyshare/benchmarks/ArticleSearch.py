from typing import Any

from ..ApiClients import ArticleApiClient
from multiprocessing import Pool
import time
from termcolor import colored
from tqdm import tqdm
import random
import datetime
from queue import Queue
import json
from requests import Session, Response
from requests.adapters import HTTPAdapter
import sys
import os
import uuid


def search_article_api(cli: ArticleApiClient) -> Response:
    query = uuid.uuid4().hex.upper()[0:6]
    return cli.search_articles(query=query, page=random.randint(1, 100), page_size=100)


class ArticleSearch:
    def __init__(self, settings: dict[str, Any]):
        self.env = settings["env"]
        self.rps = settings["requests_per_second"]
        self.verbose = settings["verbose"]

        self.rps_bar = tqdm(position=3, bar_format="{desc}", total=1)
        self.rf_bar = tqdm(position=2, desc=colored("RECEIVED FAILED", "red"))
        self.rs_bar = tqdm(position=1, desc=colored("RECEIVED SUCCESS", "green"))
        self.sr_bar = tqdm(position=0, desc=colored("SENT", "blue"))

        self.bars = [self.rf_bar, self.rs_bar, self.sr_bar, self.rps_bar]

        self.cli = ArticleApiClient(self.env)
        requests_session = Session()
        requests_session.mount(
            "https://", HTTPAdapter(pool_connections=300, pool_maxsize=500)
        )

        self.cli.set_session(requests_session)
        self.results_to_log: Queue[Any] = Queue()

    def __update_rps(self) -> None:
        new_rps = None
        if os.path.exists("./rps"):
            try:
                with open("rps", "r") as rpsf:
                    new_rps = int(rpsf.read())
            finally:
                self.rps = new_rps or self.rps
                self.rps_bar.set_description_str(
                    "Current rps setting: {}".format(self.rps)
                )

    def __print_request(self, res: Response) -> None:
        if res.status_code in range(200, 300):
            code = colored(str(res.status_code), "green")
            self.rs_bar.update(1)
        elif res.status_code in range(300, 500):
            code = colored(str(res.status_code), "yellow")
            self.rs_bar.update(1)
        else:
            code = colored(str(res.status_code), "red")
            self.rf_bar.update(1)

        url_and_code = "{} -> {} ".format(res.url, code)
        out = url_and_code + str(res.text[:20].encode("utf-8"))

        if res.status_code not in list(range(200, 300)) or self.verbose:
            tqdm.write(out)
            self.results_to_log.put({"code": res.status_code, "body": res.text})

    def start(self) -> None:
        p = Pool(processes=100)
        tqdm.write(
            "Sending infinite requests at {} requests per second, press Ctrl-C (^C) to quit.".format(
                self.rps
            )
        )

        idx = 0

        try:
            while True:
                list(map(lambda bar: bar.refresh(), self.bars))
                if self.rps > 0:
                    p.apply_async(
                        search_article_api, (self.cli,), callback=self.__print_request
                    )
                    self.sr_bar.update(1)
                    time.sleep(1.0 / self.rps)
                    sys.stdout.flush()
                if idx % 25 == 0:  # We don't need to update rps every iteration
                    self.__update_rps()
                idx += 1
        except KeyboardInterrupt:
            list(map(lambda bar: bar.clear(), self.bars))
            list(map(lambda bar: bar.close(), self.bars))

            print("Closing thread pool...")
            p.close()
            p.terminate()
            print("Thread pool closed...")

            result_list = []
            while not self.results_to_log.empty():
                result_list.append(self.results_to_log.get(timeout=10))

            if result_list:
                timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
                log_file_name = "{}-articlesearch-benchmarking-results.json".format(
                    timestamp
                )

                with open(log_file_name, "w") as ef:
                    json.dump(result_list, ef)
            else:
                print("Nothing to log :)")
