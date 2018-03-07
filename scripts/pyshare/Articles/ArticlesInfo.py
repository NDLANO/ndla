from bs4 import BeautifulSoup
from threading import Thread
from urlparse import urlparse
from itertools import groupby

from ..ApiClients import ArticleApiInternClient, MigrationApiClient
from ..ndla_utils import error_message, generate_ndla_frontend_url


class ArticlesInfo:
    @staticmethod
    def tasks():
        return {
            "listembeds": ArticlesInfo.get_embed_list,
            "querysearch": ArticlesInfo.querysearch,
        }

    def __init__(self, settings):
        self.task_name = settings["task"]
        if self.task_name not in self.tasks():
            raise Exception("No task called '{}'. Must be one of {}".format(settings["task"], self.tasks().keys()))

        if self._verify_settings(settings) > 0:
            raise Exception("Too many missing arguments")

        self.env = settings["env"]
        self.subject_id = settings.get("subject_id")
        self.query_string = settings.get("query-string")
        self.cli = ArticleApiInternClient(self.env)
        self.migration_cli = MigrationApiClient()
        self.verbose = settings["verbose"]

    def _verify_settings(self, settings):
        required_task_params = {
            "listembeds": [],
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

    def _get_embeds(self, article, embeds):
        def not_h5p_or_empty(x):
            host = urlparse(x).netloc
            return host not in ["h5p-test.ndla.no", None, ""]

        urls = filter(not_h5p_or_empty, map(lambda x: x.attrs["data-url"], embeds))
        if not urls:
            return

        nid = urlparse(article["oldNdlaUrl"]).path.split("/")[-1]
        subject_names = set(map(lambda x: x["title"], self.migration_cli.get_subjects_for_node(nid)))

        supported_lang = article["supportedLanguages"][0]
        supported_lang = supported_lang if supported_lang != "unknown" else "nb"
        return {
            "embed_urls": ", ".join(urls),
            "old_ndla_url": "https:{}".format(article["oldNdlaUrl"]),
            "new_name_url": "https://ndla-frontend.{}api.ndla.no/{}/article/{}".format(self.env + "." if self.env != "prod" else "", supported_lang, article["id"]),
            "subjects": subject_names,
            "nid": nid
        }

    # input = {"key": [1, 2], "url": "https://url.no"}
    # transform_dict(input, "key") -> [{"key": 1, "url": "https://url.no"}, {"key": 2, "url": "https://url.no"}]
    def transform_dict(self, d, key):
        return [dict(d.items() + [(key, v)]) for v in d[key]]

    def get_embed_list(self):
        results = self._querysearch("embed[data-resource='external'],embed[data-resource='iframe'],embed[data-resource='nrk']")
        urls = []
        for article, embeds in results:
            embeds = self._get_embeds(article, embeds)
            if not embeds:
                continue

            urls += self.transform_dict(embeds, "subjects")

        sorted_urls = sorted(urls, key=lambda x: x["subjects"])
        grouped_by_subject = groupby(sorted_urls, lambda x: x["subjects"])

        for subject, urls in grouped_by_subject:
            print subject.encode("utf-8")
            for url in urls:
                print u"    {}, {}, {}".format(url["new_name_url"], url["nid"], url["embed_urls"])

    def _query_string_content(self, content, query):
        return BeautifulSoup(content, "html.parser").select(query)

    def query_search_articles_range(self, query_string, page, page_size, results, thread_id):
        articles = self.cli.get_article_dumps(page, page_size)
        query_results = []
        for article in articles["results"]:
            res = self._query_string_content(article["content"]["content"], query_string)
            query_results += [(res, article)]

        results[thread_id] = query_results

    def _querysearch(self, query_string, cb=None):
        total_articles = self.cli.get_article_dumps(0, 0)["totalCount"]
        page_size = 50
        num_threads = (total_articles / page_size) + 1

        results = [None]*num_threads
        threads = [Thread(target=self.query_search_articles_range, args=(query_string, page, page_size, results, page - 1)) for page in range(1, num_threads + 1)]
        for t in threads:
            t.start()

        result = []
        for thread_nr, t in enumerate(threads):
            t.join()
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
                print "Matched in article with id {}: {}".format(article["id"], res)
            else:
                paths = ", ".join(map(self.get_html_path_to_tag, res))
                url = "{}/article/{}".format(generate_ndla_frontend_url(self.env), "{id}")

                print u"{} - {}".format(article["oldNdlaUrl"], url.format(id=article["id"]), paths)
        self._querysearch(self.query_string, print_cb)
