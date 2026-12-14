import os
from typing import BinaryIO, Any

from ..ApiClients import ImageApiClient
from multiprocessing.dummy import Pool
import time
import requests
import shutil
from tqdm import tqdm


class ImageScaling:
    def __init__(self, settings: dict[str, Any]):
        self.env = settings["env"]
        self.threads = settings["threads"]

        self.urls = self.fetch_images()

    def fetch_images(self) -> list[str]:
        cli = ImageApiClient(self.env)

        def get_image_url(page: int) -> list[str]:
            res = cli.search_images(page=page, page_size=100, sort="-id")
            if res:
                return [r["previewUrl"] for r in res["results"]]
            return []

        p = Pool(10)
        list_of_url_lists = p.map(get_image_url, list(range(1, 100)))
        p.close()

        return [url for url_list in list_of_url_lists if url_list for url in url_list]

    @staticmethod
    def download_image(url: str, outfile: BinaryIO, width: int | None = None) -> bool:
        resp = requests.get(url, params={"width": width}, stream=True)

        resp.raw.decode_content = True
        shutil.copyfileobj(resp.raw, outfile)
        return resp.status_code == 200

    def fetch_img_variations(self, url: str, widths: list[int]) -> int:
        devnull = open(os.devnull, "wb")
        tot_succeeded = 0
        for width in widths:
            tot_succeeded += int(self.download_image(url, devnull, width))
        return tot_succeeded

    def start(self) -> None:
        urls = self.urls
        widths = list(range(100, 1500, 100))

        print(("Using {} threads".format(self.threads)))
        p = Pool(self.threads)

        start = time.time()
        list(
            tqdm(
                p.imap(lambda url: self.fetch_img_variations(url, widths), urls),
                total=len(urls),
            )
        )
        print(
            (
                "Downloaded {} images with {} different widths. Total {} images in {:.1f} seconds".format(
                    len(urls), len(widths), len(widths) * len(urls), time.time() - start
                )
            )
        )
