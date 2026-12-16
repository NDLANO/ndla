import datetime
import json
import os
import random
import sys
import time
import uuid
from multiprocessing import Pool
from queue import Queue
from typing import Any

from requests import Response, Session
from requests.adapters import HTTPAdapter
from termcolor import colored
from tqdm import tqdm

from ..ApiClients import ArticleApiClient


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
                with open("rps") as rpsf:
                    new_rps = int(rpsf.read())
            finally:
                self.rps = new_rps or self.rps
                self.rps_bar.set_description_str(f"Current rps setting: {self.rps}")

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

        url_and_code = f"{res.url} -> {code} "
        out = url_and_code + str(res.text[:20].encode("utf-8"))

        if res.status_code not in list(range(200, 300)) or self.verbose:
            tqdm.write(out)
            self.results_to_log.put({"code": res.status_code, "body": res.text})

    def start(self) -> None:
        p = Pool(processes=100)
        tqdm.write(
            f"Sending infinite requests at {self.rps} requests per second, press Ctrl-C (^C) to quit."
        )

        idx = 0

        try:
            while True:
                for bar in self.bars:
                    bar.refresh()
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
            for bar in self.bars:
                bar.clear()
            for bar in self.bars:
                bar.close()

            print("Closing thread pool...")
            p.close()
            p.terminate()
            print("Thread pool closed...")

            result_list = []
            while not self.results_to_log.empty():
                result_list.append(self.results_to_log.get(timeout=10))

            if result_list:
                timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
                log_file_name = f"{timestamp}-articlesearch-benchmarking-results.json"

                with open(log_file_name, "w") as ef:
                    json.dump(result_list, ef)
            else:
                print("Nothing to log :)")
