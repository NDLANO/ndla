from .ApiClientBase import ApiClientBase, InternApiClientBase
from ..ndla_utils import fail_with_message

class ArticleImportInternClient(InternApiClientBase):
    def __init__(self, env, force_update_articles, import_id):
        InternApiClientBase.__init__(self, env, "article-import", 80, 30023)
        self.import_id = import_id
        self.force_update_articles = force_update_articles

    def import_node(self, node_id, num_retries=1):
        for i in range(0, num_retries + 1):
            response = self.post("/intern/import/{}".format(node_id),
                                 None,
                                 timeout=60*10,
                                 params={"forceUpdate": self.force_update_articles, "importId": self.import_id})
            if response.status_code == 200:
                return response.json()
        raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
            node_id, response.status_code, response.text.encode("utf-8")))

    # Look for the message in the response containing new node id;
    # Success_messages looks like: "Successfully imported node node_id: new_id"
    def get_article_id_from_import_status(self, node_id, import_status):
        success_message = [x for x in import_status["messages"] if "Successfully imported node {}:".format(node_id) in x][0].split()
        node_id, new_id = success_message[-2].replace(":", ""), success_message[-1]

        if node_id != node_id:
            fail_with_message("BUG: {} does not equal".format(node_id, node_id))

        return new_id

