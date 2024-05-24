from .ndla_utils import fail_with_message
from .ApiClients import ArticleApiInternClient
from tabulate import tabulate


class ArticleApiMetaInfo:
    @staticmethod
    def get_meta_info_class(meta_type):
        if meta_type == "embedurls":
            return ArticleApiMetaInfo.ArticleEmbedInfo
        else:
            raise Exception("No Article Meta info class with type {}".format(meta_type))

    class ArticleEmbedInfo:
        def __init__(self, settings):
            self.__subject_id = settings["subject_id"]
            self.__cli = ArticleApiInternClient(settings["env"])

        def start(self):
            res = self.__cli.get_embed_urls_by_subject(self.__subject_id)
            if not res:
                fail_with_message("Failed to retrieve embed urls")

            print("Embed urls for fag med node id {}:".format(self.__subject_id))

            rows = []
            for nid in list(res.keys()):
                rows.append([nid, ", ".join(res[nid])])

            headers = ["Node id", "Embed Urls"]
            print(tabulate(rows, headers, tablefmt="plain"))
