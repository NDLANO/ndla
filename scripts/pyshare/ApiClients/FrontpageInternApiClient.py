from typing import Any

from requests import Response

from .ApiClientBase import InternApiClientBase


class FrontpageInternApiClient(InternApiClientBase):
    def __init__(self, env: str):
        InternApiClientBase.__init__(self, env, "frontpage-api", 80, 30025)

    def create_subject_page(self, subject_data: dict[Any, Any]) -> Response:
        return self.post("/intern/subjectpage", subject_data)

    def update_subject_page(self, id: int, subject_data: dict[Any, Any]) -> Response:
        return self.put("/intern/subjectpage/{}".format(id), subject_data)

    def get_subject_page_id_from_external(self, nid: str) -> Response:
        return self.get("/intern/subjectpage/external/{}".format(nid))

    def get_subject_page(self, id: int) -> Response:
        return self.get("/frontpage-api/v1/subjectpage/{}".format(id))

    def get_frontpage_data(self) -> Response:
        return self.get("/frontpage-api/v1/frontpage/")

    def update_frontpage_data(self, data: dict[Any, Any]) -> Response:
        return self.post("/intern/frontpage", data)
