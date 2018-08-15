from ..ApiClients import ArticleApiClient
from multiprocessing.dummy import Pool
import time
from termcolor import colored
from tqdm import tqdm
import random


class ArticleSearch:
    def __init__(self, settings):
        self.env = settings["env"]
        self.rps = settings["requests_per_second"]

        self.rf_bar = tqdm(position=2, desc=colored("RECEIVED FAILED", "red"))
        self.rs_bar = tqdm(position=1, desc=colored("RECEIVED SUCCESS", "green"))
        self.sent_requests_pbar = tqdm(position=0, desc=colored("SENT", "blue"))

        self.cli = ArticleApiClient(self.env)

    def __print_request(self, res):
        if res.status_code in range(200, 300):
            code = colored(res.status_code, 'green')
            self.rs_bar.update(1)
        elif res.status_code in range(300, 400):
            code = colored(res.status_code, 'yellow')
            self.rs_bar.update(1)
        else:
            code = colored(res.status_code, 'red')
            self.rf_bar.update(1)

        url_and_code = "{} -> {} ".format(res.url, code)
        out = url_and_code + res.text[:20].encode('utf-8')

        if res.status_code not in range(200, 300):
            tqdm.write(out)

    def __send_request(self):
        return self.cli.search_articles(random.randint(1, 100))

    def start(self):
        p = Pool(processes=self.rps / 2)

        tqdm.write("Sending infinite requests at {} requests per second, press Ctrl-C (^C) to quit.".format(self.rps))

        try:
            while True:
                if self.rps > 0:
                    p.apply_async(self.__send_request, (), callback=self.__print_request)
                    self.sent_requests_pbar.update(1)
                    time.sleep(1.0/self.rps)
        except KeyboardInterrupt:
            p.terminate()
