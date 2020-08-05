from .LegacyArticlesBase import LegacyArticlesBase


class QuerySearch(LegacyArticlesBase):
    @staticmethod
    def add_args(parser):
        LegacyArticlesBase.add_args(parser)
        parser.add_argument("query_string", help="A beautifulsoup query string. F.ex: \"embed[data-resource='footnote']\". For documentation, see: https://www.crummy.com/software/BeautifulSoup/bs4/doc/#css-selectors")

    @staticmethod
    def help():
        return "Search articles in environment with css selector. (see: https://www.crummy.com/software/BeautifulSoup/bs4/doc/#css-selectors)"

    def start(self):
        def print_cb(article, res):
            if self.verbose:
                print("Matched in article with id {}: {}".format(article["id"], res))
            else:
                paths = ", ".join(map(self.get_html_path_to_tag, res))
                print("Found {} match(es) in {} article with id {}: {}".format(len(res), article["articleType"],
                                                                               article["id"], paths))

        self._querysearch(self.query_string, print_cb)

    @staticmethod
    def get_html_path_to_tag(match):
        res = [match.name] + [parent.name for parent in match.parents]
        string_path = ".".join(reversed(res[:-1]))  # exclude the top "[document]" tag
        return "'{}'".format(string_path)
