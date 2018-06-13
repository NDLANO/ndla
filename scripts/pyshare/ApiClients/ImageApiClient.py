from ApiClientBase import ApiClientBase

class ImageApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)

    def get_image(self, id):
        image = self.get("/image-api/v2/images/{}".format(id))
        if image.status_code != 200:
            return None
        return image.json()

