import sys
from .ApiClientBase import InternApiClientBase
from ..settings import intern_article_import_host, logger

class ArticleImportInternClient(InternApiClientBase):
    def __init__(self, force_update_articles, import_id):
        InternApiClientBase.__init__(self, intern_article_import_host)
        self.force_update_articles = force_update_articles
        self.import_id = import_id

    def import_node(self, node_id, num_retries=1):
        for i in range(0, num_retries + 1):
            response = self.post("/intern/import/{}".format(node_id),
                                 None,
                                 timeout=60*10,
                                 params={"forceUpdate": self.force_update_articles, "importId": self.import_id})
            if response.status_code == 200:
                return response.json()
        raise Exception("{}: Failed to import node {}: HTTP status code={}, message from server={}".format(
            response.url, node_id, response.status_code, response.text.encode("utf-8")))

    # Look for the message in the response containing new node id; Success_messages looks like: "Successfully imported node node_id: new_id"
    def get_article_id_from_import_status(self, node_id, import_status):
        success_message = [x for x in import_status["messages"] if "Successfully imported node {}:".format(node_id) in x][0].split()
        node_id, new_id = success_message[-2].replace(":", ""), success_message[-1]

        if node_id != node_id:
            logger.error("BUG: {} does not equal".format(node_id, node_id))
            sys.exit(1)

        return new_id

