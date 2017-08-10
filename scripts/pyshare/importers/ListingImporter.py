from BeautifulSoup import BeautifulSoup

from ..ApiClients import ArticleApiClient, ArticleApiInternClient, ArticleConverterClient, ListingApiClient
from ..ndla_utils import read_csv_file, warning_message, milestone_message,fail_with_message

class ListingImporter:
    def __init__(self, settings, init_clis=True):
        self.__env = settings["env"]
        self.__file = settings["file"]
        self.__theme = settings["theme"]

        if init_clis:
            self.__init_clients()

    def __init_clients(self):
        self.__article_intern_cli = ArticleApiInternClient(self.__env)
        self.__article_api_cli = ArticleApiClient(self.__env)
        self.__article_converter_cli = ArticleConverterClient(self.__env)
        self.__listing_api_cli = ListingApiClient(self.__env)

    def start(self):
        print("Importing covers into theme:" + self.__theme)
        covers = self.__read_csv()
        for cover in covers:
            self.__import_cover(cover)

    def __import_article(self, node_id):
        try:
            import_status = self.__article_intern_cli.import_node(node_id)
        except:
            return None

        return self.__article_intern_cli.get_article_id_from_import_status(node_id, import_status)

    def __read_csv(self):
        return read_csv_file(self.__file)

    def __get_description(self, article_id, lang):
        d = self.__article_api_cli.get_introduction(article_id, lang) or self.__article_api_cli.get_content(article_id, lang)
        text = BeautifulSoup(d).text
        first_sentence = text[:text.find(".")]

        return first_sentence

    def __get_cover_photo(self, article_id, lang):
        content = self.__article_converter_cli.get_content(article_id, lang)
        # print('article content', content)
        image = BeautifulSoup(content).find("img")
        print('get cover photo for article id: ', article_id)
        print(image["src"])
        if not image:
            return "https://test.api.ndla.no/image-api/raw/ndla%20logo.jpg"
        return image["src"]

    def __get_labels(self, cover):
        # print('get labels cover', cover)
        label_keys = [label_key for label_key in cover.keys() if label_key.startswith("Labels for \"")]
        label_keys = [label_key for label_key in label_keys if not "fyll inn selv" in label_key]

        # print('label_keys',label_keys)

        def extract_label_type(label):
            return label.split("\"")[1::2][0]

        labels = []
        for label_key in label_keys:
            entry = {"labels": map(lambda x: x.strip(), cover[label_key].split(","))}
            # print('entry', entry)
            label_type = extract_label_type(label_key)
            # print('label_type', label_type)
            if label_type:
                entry["type"] = label_type

            labels += [entry]

        # print('labels:', labels)
        return labels

    def __csv_cover_to_api_cover_with_langs(self, cover, article_id):
        langs = self.__article_api_cli.get_languages(article_id)
        covers = []
        for language in langs:
            cover_photo = cover[u"bilde url hvis ikke f\u00f8rste fra artikkel brukes, evt. nytt utsnitt"].strip()
            if not cover_photo:
                cover_photo = self.__get_cover_photo(article_id, language)

            covers += [{
                "language": language,
                "description": self.__get_description(article_id, language),
                "title": cover["Tittel"],
                "coverPhotoUrl": cover_photo,
                "articleApiId": int(article_id),
                "labels": self.__get_labels(cover),
                "theme": self.__theme
            }]

        return covers

    def __add_first_cover(self, first_cover, node_id):
        first_cover["oldNodeId"] = int(node_id)
        main_cover = self.__listing_api_cli.new_cover(first_cover)
        cover_id = main_cover["id"]

        if "ALREADY_EXISTS" in main_cover.get("code", ""):
            current_revision = self.__listing_api_cli.get_cover(cover_id)["revision"]
            first_cover["revision"] = current_revision
            if not self.__listing_api_cli.update_cover(cover_id, first_cover):
                fail_with_message("Something is not right with the backend server, and i can't continue")

            milestone_message(u"updated cover {} with id {} for ndla node id {}".format(first_cover["title"], cover_id, node_id))
            return cover_id, current_revision + 1
        else:
            milestone_message(u"created cover {} with id {} for ndla node id {}".format(first_cover["title"], cover_id, node_id))
            return cover_id, main_cover["revision"]

    def __import_cover(self, covers):
        node_id = covers["NDLA node id"]
        article_id = self.__import_article(node_id)
        if not article_id:
            warning_message("Failed to import article with node id {}. Can't continue to import cover..".format(node_id))
            return

        cover_with_langs = self.__csv_cover_to_api_cover_with_langs(covers, article_id)
        first_cover = cover_with_langs.pop(0)
        cover_id, current_revision = self.__add_first_cover(first_cover, node_id)

        for cover in cover_with_langs:
            cover["revision"] = current_revision
            current_revision += 1
            if not self.__listing_api_cli.update_cover(cover_id, cover):
                warning_message("Failed to add language {} to cover with id".format(cover["language"], cover_id))

