from bs4 import BeautifulSoup
from tabulate import tabulate
from threading import Thread

from ..ApiClients import ArticleApiInternClient
from ..ndla_utils import fail_with_message, error_message


class ArticlesInfo:
    @staticmethod
    def tasks():
        return {
            "listembeds": ArticlesInfo.list_embed_resources,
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
        self.verbose = settings["verbose"]

    def _verify_settings(self, settings):
        required_task_params = {
            "listembeds": ["subject_id"],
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

    def list_embed_resources(self):
        res = self.cli.get_embed_urls_by_subject(self.subject_id)
        if not res:
            fail_with_message("Failed to retrieve embed urls")

        print "Embed urls for fag med node id {}:".format(self.subject_id)

        rows = []
        for nid in res.keys():
            rows.append([nid, ", ".join(res[nid])])

        headers = ["Node id", "Embed Urls"]
        print tabulate(rows, headers, tablefmt="plain")

    def _query_string_content(self, content, query):
        return BeautifulSoup(content, "html.parser").select(query)

    def query_search_articles_range(self, page, page_size, results, thread_id):
        articles = self.cli.get_article_dumps(page, page_size)
        query_results = []
        for article in articles["results"]:
            res = self._query_string_content(article["content"]["content"], self.query_string)
            query_results += [(res, article)]

        results[thread_id] = query_results

    @staticmethod
    def get_html_path_to_tag(match):
        res = [match.name] + [parent.name for parent in match.parents]
        string_path = ".".join(reversed(res[:-1])) # exclude the top "[document]" tag
        return "'{}'".format(string_path)

    def querysearch(self):
        total_articles = self.cli.get_article_dumps(0, 0)["totalCount"]
        page_size = 50
        num_threads = (total_articles / page_size) + 1

        results = [None]*num_threads
        threads = [Thread(target=self.query_search_articles_range, args=(page, page_size, results, page - 1)) for page in range(1, num_threads + 1)]
        for t in threads:
            t.start()

        for thread_nr, t in enumerate(threads):
            t.join()
            for res, article in results[thread_nr]:
                if len(res) < 1:
                    continue

                if self.verbose:
                    print "Matched in article with id {}: {}".format(article["id"], res)
                else:
                    paths = ", ".join(map(self.get_html_path_to_tag, res))
                    print u"Found {} match(es) in {} article with id {}: {}".format(len(res), article["articleType"], article["id"], paths)
