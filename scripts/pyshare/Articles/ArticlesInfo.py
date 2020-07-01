from bs4 import BeautifulSoup
from threading import Thread
from urllib.parse import urlparse
from itertools import groupby

from ..ApiClients import ArticleApiInternClient, MigrationApiClient, DraftApiInternClient
from ..ndla_utils import error_message
from ..ndla_settings import ndla_frontend_host

class ArticlesInfo:
    @staticmethod
    def tasks():
        return {
            "listembeds": ArticlesInfo.list_embeds,
            "listh5p": ArticlesInfo.list_h5p,
            "listfiles": ArticlesInfo.list_files,
            "querysearch": ArticlesInfo.querysearch,
        }

    def __init__(self, settings):
        self.task_name = settings["task"]
        if self.task_name not in self.tasks():
            raise Exception("No task called '{}'. Must be one of {}".format(settings["task"], list(self.tasks().keys())))

        if self._verify_settings(settings) > 0:
            raise Exception("Too many missing arguments")

        self.env = settings["env"]
        self.subject_id = settings.get("subject_id")
        self.query_string = settings.get("query-string")
        self.cli = DraftApiInternClient(self.env) if settings.get('drafts') else ArticleApiInternClient(self.env)
        self.migration_cli = MigrationApiClient()
        self.verbose = settings["verbose"]

    def _verify_settings(self, settings):
        required_task_params = {
            "listembeds": [],
            "listh5p": [],
            "listfiles": [],
            "querysearch": ["query-string"]
        }
        num_errors = 0
        for required in required_task_params[self.task_name]:
            if not settings.get(required):
                error_message("Missing parameter {} for task {}".format(required, self.task_name))
                num_errors += 1
        return num_errors

    def __call__(self):
        return self.tasks()[self.task_name](self)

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

    def list_embeds(self):
        self._get_embed_list("embed[data-resource='external'],embed[data-resource='iframe'],embed[data-resource='nrk']")

    def list_h5p(self):
        self._get_embed_list("embed[data-resource='h5p']", "data-path")

    def list_files(self):
        self._get_embed_list("embed[data-resource='file']", "data-path")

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
                visual_element = [content.get("visualElement", '') for content in article.get("visualElement",[])]
                res = self._query_string_content("".join(contents + visual_element), query_string)
                query_results += [(res, article)]

        results[thread_id] = query_results

    def _querysearch(self, query_string, cb=None):
        total_articles = self.cli.get_article_dumps(0, 0)["totalCount"]
        page_size = 50
        num_threads = (total_articles // page_size) + 1

        results = [None]*num_threads
        threads = [Thread(target=self.query_search_articles_range, args=(query_string, page, page_size, results, page - 1)) for page in range(1, num_threads + 1)]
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

    @staticmethod
    def get_html_path_to_tag(match):
        res = [match.name] + [parent.name for parent in match.parents]
        string_path = ".".join(reversed(res[:-1])) # exclude the top "[document]" tag
        return "'{}'".format(string_path)

    def querysearch(self):
        def print_cb(article, res):
            if self.verbose:
                print("Matched in article with id {}: {}".format(article["id"], res))
            else:
                paths = ", ".join(map(self.get_html_path_to_tag, res))
                print("Found {} match(es) in {} article with id {}: {}".format(len(res), article["articleType"], article["id"], paths))
        self._querysearch(self.query_string, print_cb)
