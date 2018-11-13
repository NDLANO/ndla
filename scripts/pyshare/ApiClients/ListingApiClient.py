from .ApiClientBase import ApiClientBase


class ListingApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)

        self.__content = {}

    def get_cover(self, cover_id):
        return self.get("/listing-api/v1/listing/{}".format(cover_id)).json()

    def new_cover(self, cover):
        req = self.post("/listing-api/v1/listing", cover)
        return req.json()

    def update_cover(self, id, cover):
        req = self.put("/listing-api/v1/listing/{}".format(id), cover)
        return req.status_code == 200
