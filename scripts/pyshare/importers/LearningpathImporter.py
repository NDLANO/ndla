import json

import datetime

from ..ApiClients import LearningpathInternApiClient, MigrationApiClient
from ..ndla_utils import info_message, ProgressReport, get_ndla_source_host, milestone_message
from .ImportResult import ImportResult

class LearningpathImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__migration_cli = MigrationApiClient()
        self.node_id = settings.get("node_id")

    def start(self):
        with LearningpathInternApiClient(self.__env) as cli:
            milestone_message(self.__import_learningpaths(cli))

    def __import_learningpaths(self, cli):
        timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
        links_file_name = "{}-learningpath-import-results.txt".format(timestamp)
        exceptions_file_name = "{}-learningpath-import-exceptions.log".format(timestamp)

        node_ids = [self.node_id] if self.node_id else self.__migration_cli.get_all_learningpathIds()
        return self.import_learningpaths_from_nid_list(node_ids, cli, links_file_name, exceptions_file_name)

    def import_learningpaths_from_nid_list(self, node_ids, cli, links_file_name, exceptions_file_name):
        info_message("Importing {} learningpaths to {}".format(len(node_ids), self.__env))
        info_message("Writing exceptions log to {}".format(exceptions_file_name))
        info_message("Writing links to {}".format(links_file_name))
        source_host = get_ndla_source_host(self.__env)

        import_result = ImportResult(links_file_name, exceptions_file_name, "learningpaths", len(node_ids))
        progress = ProgressReport()
        with open(exceptions_file_name, "a", 1) as exceptions_output, open(links_file_name, "a", 1) as links_otput:
            for nid in progress(node_ids):
                try:
                    res = cli.import_learningpath(nid)
                    print >>links_otput, "https://{}/node/{} - https://learningpath-frontend.{}.api.ndla.no/learningpaths/{}".format(source_host, nid, self.__env, res["id"])
                    import_result.update_imported(nid)
                except Exception as e:
                    exceptions_output.write(json.dumps({"http://red.ndla.no/node/{}".format(nid): u"{}".format(e)}, indent=2))
                    import_result.update_failed(nid)
                except KeyboardInterrupt:
                    break

        return import_result
