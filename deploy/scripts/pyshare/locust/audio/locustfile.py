import os
import random

from locust import HttpUser, between, task

env = os.environ.get("NDLA_LOCUST_ENV", "test")
if env != "prod":
    api_domain = f"https://{env}.api.ndla.no"
    frontend_domain = f"https://www.{env}.api.ndla.no"
else:
    api_domain = "https://api.ndla.no"
    frontend_domain = "https://www.api.ndla.no"

query_strings = [
    "apekatt",
    "sommerfugl",
    "nrk",
    "kylling",
    "norge",
    "kina",
    "lapskaus",
    "krabbe",
    "sør",
    "nord",
]


def get_query() -> str:
    return random.choice(query_strings)


no_cache_header = {"Cache-Control": "no-cache"}


class QuickstartUser(HttpUser):
    host = api_domain
    wait_time = between(0, 0.1)  # type: ignore

    @task(100)
    def simple_search(self) -> None:
        self.client.get(
            f"/audio-api/v1/audio/?query={get_query()}", headers=no_cache_header
        )

    @task(100)
    def get_single(self) -> None:
        rand_id = random.randint(1, 100)
        self.client.get(f"/audio-api/v1/audio/{rand_id}", headers=no_cache_header)
