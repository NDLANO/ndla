import requests
import datetime
import json

from .MigrationApiClient import MigrationApiClient
from ..ssh_utils import NDLASSHTunnel
from ..ndla_utils import milestone_message, fail_with_message, read_csv_file, ProgressReport

class ArticleImporter:
    importable_article_types = ["fagstoff", "oppgave", "veiledning", "aktualitet", "emneartikkel"]

    def __init__(self, settings):
        self.__env = settings["env"]
        self.__file = settings["file"]
        self.__reimport_all = settings["reimport_all"]
        self.__subject_id = settings["subject_id"]
        self.__types_to_import = settings["types_to_import"]
        self.__migration_cli = MigrationApiClient()


    def start(self):
        if self.__file:
            import_function = self.__import_articles_from_csv_file
        elif self.__reimport_all:
            import_function = self.__reimport_articles
        else:
            import_function = self._import_articles

        if self.__env == "local":
            import_function('localhost', 30002)
        else:
            with NDLASSHTunnel(self.__env, 'article-api', 'localhost', 80) as tunnel:
                import_function(tunnel.local_bind_address, tunnel.local_bind_port)


    def __get_all_imported_article_nodes(self, host, port):
        url = "http://{}:{}/intern/ids".format(host, port)
        response = requests.get(url)
        json_response = response.json()
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve node ids from article api. The error was: {}".format(str(json_response)))
        return json_response


    def __import_node(self, node_id, host, port, num_retries=1):
        url = "http://{}:{}/intern/import/{}".format(host, port, node_id)

        for i in range(0, num_retries + 1):
            response = requests.post(url, timeout=30)
            if response.status_code == 200:
                return response.json()
        raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
            node_id, response.status_code, response.text))


    # Look for the message in the response containing new node id; Success_messages looks like: "Successfully imported node node_id: new_id"
    def __get_article_id_from_import_status(self, node_id, import_status):
        success_message = [x for x in import_status["messages"] if "Successfully imported node {}:".format(node_id) in x][0].split()
        node_id, new_id = success_message[-2].replace(":", ""), success_message[-1]

        if node_id != node_id:
            fail_with_message("BUG: {} does not equal".format(node_id, node_id))

        return new_id


    def __import_articles_from_node_id_list(self, node_ids, host, port, filename_prefix=""):
        timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
        links_file_name = "{}{}.import_results.txt".format(filename_prefix, timestamp)
        log_file_name = "{}{}-article-import.log".format(filename_prefix, timestamp)
        exceptions_file_name = "{}{}-article-import_exceptions.log".format(filename_prefix, timestamp)

        milestone_message("Importing {} articles to {}".format(len(node_ids), self.__env))
        milestone_message("Writing list with links to old and new article to file {}".format(links_file_name))
        milestone_message("Writing import log to {}".format(log_file_name))
        milestone_message("Writing exceptions log to {}".format(exceptions_file_name))

        progress = ProgressReport(len(node_ids)) # TODO

        with open(links_file_name, "a") as links_ouput, open(log_file_name, "a") as log_ouput, open(exceptions_file_name, "a") as exceptions_output:
            for nid in node_ids:
                try:
                    import_status = self.__import_node(nid, host, port)
                    new_id = self.__get_article_id_from_import_status(nid, import_status)

                    print >>log_ouput, "\"%s\": %s," % (node_id, import_status)
                    print >>links_ouput, "http://ndla.no/node/{} - http://ndla-frontend.{}.api.ndla.no/article/{}".format(nid, self.__env, new_id)
                except Exception as e:
                    exceptions_output.write(json.dumps({nid: "{}".format(e)}, indent=2))
                except KeyboardInterrupt:
                    break
                progress.processed_one()


    def __reimport_articles(self, host, port):
        ids = self.__get_all_imported_article_nodes(host, port)
        exteral_ids = [x["externalId"] for x in ids if "externalId" in x]
        self.__import_articles_from_node_id_list(exteral_ids, host, port)


    def __import_articles_from_csv_file(self, host, port):
        nodes_to_import = filter(lambda x: x["type"] in self.importable_article_types, read_csv_file(self.__file))
        self.__import_articles_from_node_id_list(map(lambda n: n["nid"], nodes_to_import), self.__env, host, port)


    def __group_resources_by_type(self, resources):
        res_type = "resourceType"
        ret = {}
        for entry in resources:
            if not entry[res_type] in ret.keys():
                ret[entry[res_type]] = [entry["nodeId"]]
            else:
                ret[entry[res_type]] += [entry["nodeId"]]

        return ret


    # flatten a list of lists
    # e.g flatten_list([[1, 2], [3, 4]]) == [1, 2, 3, 4]
    def __flatten_list(self, lst):
        return [item for sublist in lst for item in sublist]


    def __import_all_articles_by_subject(self, host, port):
        subjects = self.__migration_cli.get_all_subjects()
        subject_count = len(subjects)
        finished_subjects = 0
        for subject in subjects:
            filename_prefix = "{}-{}-".format(subject["nid"], subject["title"].encode("utf-8"))
            resources = self.__migration_cli.get_resources_for_subject(subject["nid"])
            resources_by_type = self.__group_resources_by_type(resources)
            nodes_to_import = self.__flatten_list([resources_by_type.get(node_type, []) for node_type in self.__types_to_import])

            self.__import_articles_from_node_id_list(nodes_to_import, host, port, filename_prefix)
            finished_subjects += 1
            milestone_message("------- Finished with {}/{} subjects -------".format(finished_subjects, subject_count))


    def __count_resources(self, resources):
        return {x: len(resources[x]) for x in resources.keys()}


    def _import_articles(self, host, port):
        if self.__subject_id == "all":
            self.__import_all_articles_by_subject(host, port)
        else:
            resources = self.__migration_cli.get_resources_for_subject(self.__subject_id)
            resources_by_type = self.__group_resources_by_type(resources)
            num_resources = self.__count_resources(resources_by_type)
            nodes_to_import = self.__flatten_list([resources_by_type.get(node_type, []) for node_type in self.__types_to_import])

            print json.dumps(num_resources, indent=2)
            self.__import_articles_from_node_id_list(nodes_to_import, host, port)

