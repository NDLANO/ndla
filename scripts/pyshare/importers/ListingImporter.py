from bs4 import BeautifulSoup
from json import dumps
from urllib.parse import urlparse
from uuid import uuid4

from ..ApiClients import ArticleImportInternClient, ArticleApiInternClient, ArticleApiClient, ArticleConverterInternClient, ListingApiClient, ImageApiInternClient
from ..ndla_utils import read_csv_file, warning_message, milestone_message, fail_with_message

class ListingImporter:
    def __init__(self, settings, init_clis=True):
        self.__env = settings["env"]
        self.__file = settings["file"]
        self.__theme = settings["theme"]
        self.__force_update_articles = settings.get("force-update-articles", False)
        self.__import_id = settings.get("import-id", uuid4())

        if init_clis:
            self.__init_clients()

    def __init_clients(self):
        self.__article_import_cli = ArticleImportInternClient(self.__env, self.__force_update_articles, self.__import_id)
        self.__article_intern_cli = ArticleApiInternClient(self.__env)
        self.__article_cli = ArticleApiClient(self.__env)
        self.__article_converter_cli = ArticleConverterInternClient(self.__env)
        self.__listing_api_cli = ListingApiClient(self.__env)
        self.__image_api_cli = ImageApiInternClient(self.__env)

    def start(self):
        print(("Importing covers into theme:" + self.__theme))
        covers = self.__read_csv()
        for cover in covers:
            self.__import_cover(cover)

    def __import_article(self, node_id):
        try:
            import_status = self.__article_import_cli.import_node(node_id)
        except:
            return None

        return self.__article_import_cli.get_article_id_from_import_status(node_id, import_status)

    def __read_csv(self):
        return read_csv_file(self.__file)

    def __get_description(self, article_id, lang):
        d = self.__article_intern_cli.get_introduction(article_id, lang) or self.__article_intern_cli.get_content(article_id, lang)
        text = BeautifulSoup(d, features="html.parser").text
        #  first_sentence = text[:text.find(".")]

        return text

    def __get_default_image(self):
        host = "{}api.ndla.no".format(self.__env + "." if self.__env != "prod" else "")
        return "https://{}/image-api/raw/ndla%20logo.jpg".format(host)

    def __get_cover_photo_by_node_id(self, node_id):
        try:
            image = self.__image_api_cli.import_image(node_id)
            return image["imageUrl"]
        except Exception as e:
            warning_message("Failed to import image with id {} ({}). Using default image".format(node_id, e))
            return self.__get_default_image()

    def __get_cover_photo_from_article(self, article_id, lang):
        content = self.__article_intern_cli.get_content(article_id, lang)
        if not content:
            return ""
        image = BeautifulSoup(content, features="html.parser").find("embed", {"data-resource": "image"})
        if not image:
            return self.__get_default_image()

        url = urlparse(image["data-url"])
        return "{}://{}/image-api/raw/id/{}".format(url.scheme, url.netloc, image["data-resource_id"])

    def __get_labels(self, cover):
        label_keys = [label_key for label_key in list(cover.keys()) if label_key.startswith("Labels for \"")]
        label_keys = [label_key for label_key in label_keys if not "fyll inn selv" in label_key]

        def extract_label_type(label):
            return label.split("\"")[1::2][0]

        labels = []
        for label_key in label_keys:
            entry = {"labels": [x.strip() for x in cover[label_key].split(";")]}
            label_type = extract_label_type(label_key)
            if label_type:
                entry["type"] = label_type

            labels += [entry]

        return labels

    # Expects an url like this: http://red.ndla.no/nb/node/145175?fag=137415
    # (it may or may not contain query params)
    def __get_ndla_nid_by_ndla_url(self, ndla_url):
        return urlparse(ndla_url).path.split("/")[-1]

    def __csv_cover_to_api_cover_with_langs(self, cover, article_id, node_id):
        langs = filter(lambda x: x != "default", self.__article_cli.get_languages(article_id))
        covers = []
        for language in langs:
            ndla_cover_photo_node_url = cover["bilde url hvis ikke f\u00f8rste fra artikkel brukes, evt. nytt utsnitt"].strip()
            if not ndla_cover_photo_node_url:
                cover_photo_url = self.__get_cover_photo_from_article(article_id, language)
            else:
                ndla_cover_photo_nid = self.__get_ndla_nid_by_ndla_url(ndla_cover_photo_node_url)
                cover_photo_url = self.__get_cover_photo_by_node_id(ndla_cover_photo_nid)

            covers += [{
                "language": language,
                "description": self.__get_description(article_id, language),
                "title": cover["Tittel"],
                "coverPhotoUrl": cover_photo_url,
                "articleApiId": int(article_id),
                "labels": self.__get_labels(cover),
                "theme": self.__theme,
                "oldNodeId": int(node_id),
            }]

        return covers

    def __add_first_cover(self, first_cover, node_id):
        main_cover = self.__listing_api_cli.new_cover(first_cover)

        if "ACCESS DENIED" in main_cover.get("code", ""):
            fail_with_message(main_cover["description"])
        elif "VALIDATION" in main_cover.get("code", ""):
            message = ["{}: {}".format(x["field"], x["message"]) for x in main_cover["messages"]]
            fail_with_message(", ".join(message))
        elif "ALREADY_EXISTS" in main_cover.get("code", ""):
            current_revision = self.__listing_api_cli.get_cover(main_cover["id"])["revision"]
            first_cover["revision"] = current_revision
            if not self.__listing_api_cli.update_cover(main_cover["id"], first_cover):
                fail_with_message("Something is not right with the backend server, and i can't continue")

            milestone_message("updated cover {} with id {} for ndla node id {}".format(first_cover["title"], main_cover["id"], node_id))
            return main_cover["id"], current_revision + 1
        else:
            milestone_message("created cover {} with id {} for ndla node id {}".format(first_cover["title"], main_cover["id"], node_id))
            return main_cover["id"], main_cover["revision"]

    def __import_cover(self, covers):
        node_id = self.__get_ndla_nid_by_ndla_url(covers["NDLA node id"])
        article_id = self.__import_article(node_id)
        if not article_id:
            warning_message("Failed to import article with node id {}. Can't continue to import cover..".format(node_id))
            return

        cover_with_langs = self.__csv_cover_to_api_cover_with_langs(covers, article_id, node_id)
        first_cover = cover_with_langs.pop(0)
        cover_id, current_revision = self.__add_first_cover(first_cover, node_id)

        for cover in cover_with_langs:
            cover["revision"] = current_revision
            current_revision += 1
            if not self.__listing_api_cli.update_cover(cover_id, cover):
                warning_message("Failed to add language {} to cover with id".format(cover["language"], cover_id))

