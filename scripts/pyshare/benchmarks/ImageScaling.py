import json
import os
from ..ApiClients import ImageApiClient
from multiprocessing.dummy import Pool
import time
import requests
import shutil
from tqdm import tqdm

class ImageScaling:
    def __init__(self, settings):
        self.env = settings["env"]
        self.threads = settings["threads"]
        self.cli = ImageApiClient(self.env)

        self.urls = self.fetch_images()

    def fetch_images(self):
        def get_image_url(page):
            res = self.cli.search_images(page=page, page_size=100, sort="-id")
            if res:
                return map(lambda r: r["previewUrl"], res["results"])

        p = Pool(10)
        list_of_url_lists = p.map(get_image_url, range(1, 100))
        p.close()

        re =  [url for url_list in list_of_url_lists if url_list for url in url_list]
        return re

    @staticmethod
    def download_image(url, outfile, width=None):
        resp = requests.get(url, params={"width": width}, stream=True)

        resp.raw.decode_content = True
        shutil.copyfileobj(resp.raw, outfile)
        return resp.status_code == 200

    def fetch_img_variations(self, url, widths):
        devnull = open(os.devnull, "wb")
        tot_succeeded = 0
        for width in widths:
            tot_succeeded += int(self.download_image(url, devnull, width))
        return tot_succeeded

    def start(self):
        urls = self.urls
        widths = list(range(100, 1500, 100))

        print("Using {} threads".format(self.threads))
        p = Pool(self.threads)

        start = time.time()
        r = list(tqdm(p.imap(lambda url: self.fetch_img_variations(url, widths), urls), total=len(urls)))
        print("Downloaded {} images with {} different widths. Total {} images in {:.1f} seconds" .format(len(urls), len(widths), len(widths)*len(urls), time.time() - start))
