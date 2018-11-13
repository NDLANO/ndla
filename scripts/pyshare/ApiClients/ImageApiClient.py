import json
import magic
import os
from .ApiClientBase import ApiClientBase


class ImageApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)

    def get_image(self, id):
        image = self.get("/image-api/v2/images/{}".format(id))
        if image.status_code != 200:
            return None
        return image.json()

    def search_images(self, page=1, page_size=10, query=None, sort=None):
        result = self.get("/image-api/v2/images/", {"page": page, "page-size": page_size, "query": query})
        if result.status_code != 200:
            return None
        return result.json()

    def upload_image(self, image_file, title, alttext, tags, caption, language, license, origin, rightsholders):
        license_descriptions = {
            "copyrighted": "copyrighted"
        }
        metadata = {
            "title": title,
            "alttext": alttext,
            "tags": tags,
            "caption": caption,
            "language": language,
            "copyright": {
                "license": {
                    "license": license,
                    "description": license_descriptions.get(license, "")
                },
                "origin": origin,
                "rightsholders": rightsholders
            }
        }

        files = {
            "metadata": json.dumps(metadata),
            "file": (os.path.basename(image_file), open(image_file, "rb"), magic.from_file(image_file, mime=True)),
        }

        resp = self.post("/image-api/v2/images/", files=files)
        if resp.status_code != 200:
            raise Exception("Failed to upload image. Message from server was '{}'".format(resp.text))
        return resp.json()
