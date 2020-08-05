from itertools import groupby
from threading import Thread

from bs4 import BeautifulSoup

from .SubCommand import SubCommand
from ..ApiClients import ArticleApiInternClient, MigrationApiClient, DraftApiInternClient
from ..ndla_settings import ndla_frontend_host


class LegacyArticlesBase(SubCommand):

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("-s", "--subject_id", help="A subject id to use. May or may not be used")
        parser.add_argument("-v", "--verbose", action="store_true", help="Be more verbose")
        parser.add_argument("-d", "--drafts", action="store_true",
                            help="Use draft-api instead of article-api when fetching embeds")

    def __init__(self, args):
        super().__init__(args)

        self.env = args.environment
        self.subject_id = args.subject_id
        self.query_string = args.query_string
        self.cli = DraftApiInternClient(self.env) if args.drafts else ArticleApiInternClient(self.env)
        self.migration_cli = MigrationApiClient()
        self.verbose = args.verbose

    def _get_embeds(self, article, embeds, attribute):
        def not_empty(x):
            return x not in [None, ""]

        urls = list(filter(not_empty, [x.attrs[attribute] for x in embeds]))
        if not urls:
            return

        return {
            "embed_urls": ", ".join(urls),
            "article_url": "https://{}/article/{}".format(ndla_frontend_host(self.env), article["id"]),
            "article_id": ["{}".format(article["id"])]
        }

    # input = {"key": [1, 2], "url": "https://url.no"}
    # transform_dict(input, "key") -> [{"key": 1, "url": "https://url.no"}, {"key": 2, "url": "https://url.no"}]
    def transform_dict(self, d, key):
        return [dict(list(d.items()) + [(key, v)]) for v in d[key]]

    def _get_embed_list(self, query, attribute="data-url"):
        results = self._querysearch(query)
        urls = []
        for article, embeds in results:
            embeds = self._get_embeds(article, embeds, attribute)
            if not embeds:
                continue
            urls += self.transform_dict(embeds, "article_id")

        sorted_urls = sorted(urls, key=lambda x: x["article_id"])
        grouped_by_article = groupby(sorted_urls, lambda x: x["article_id"])

        for article_id, urls in grouped_by_article:
            print("Artikkel: {}".format(article_id))
            for url in urls:
                print("    {}".format(url["embed_urls"]))

    def _query_string_content(self, content, query):
        return BeautifulSoup(content, "html.parser").select(query)

    def query_search_articles_range(self, query_string, page, page_size, results, thread_id):
        articles = self.cli.get_article_dumps(page, page_size)
        query_results = []
        if articles is not None:
            for article in articles.get("results", []):
                contents = [content["content"] for content in article["content"]]
                visual_element = [content.get("visualElement", '') for content in article.get("visualElement", [])]
                res = self._query_string_content("".join(contents + visual_element), query_string)
                query_results += [(res, article)]

        results[thread_id] = query_results

    def _querysearch(self, query_string, cb=None):
        total_articles = self.cli.get_article_dumps(0, 0)["totalCount"]
        page_size = 50
        num_threads = (total_articles // page_size) + 1

        results = [None] * num_threads
        threads = [
            Thread(target=self.query_search_articles_range, args=(query_string, page, page_size, results, page - 1)) for
            page in range(1, num_threads + 1)]
        for t in threads:
            t.start()

        result = []
        for thread_nr, t in enumerate(threads):
            t.join()
            if results[thread_nr] is not None:
                for res, article in results[thread_nr]:
                    if len(res) < 1:
                        continue

                    result += [(article, res)]
                    if cb:
                        cb(article, res)
        return result
