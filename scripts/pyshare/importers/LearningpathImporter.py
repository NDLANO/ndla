import json

import datetime
from uuid import uuid4

from ..ApiClients import LearningpathInternApiClient, MigrationApiClient
from ..ndla_utils import info_message, ProgressReport, get_ndla_source_host, milestone_message
from ..mapping import TaxonomyMapping
from .ImportResult import ImportResult


class LearningpathImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__migration_cli = MigrationApiClient()
        self.__only_map_imported = settings.get("only-map-imported")
        self.__disable_mapping = settings.get("disable-mapping") or self.__env == "local"
        self.__node_id_list = settings.get("node-id-list")
        self.__import_id = settings.get("import-id", uuid4())

    def start(self):
        with LearningpathInternApiClient(self.__env) as cli:
            import_status = self.__import_learningpaths(cli)
            milestone_message(import_status)

        nodes_to_map = import_status.get_imported() if self.__only_map_imported else []

        info_message("Learningpath import finished")
        if not self.__disable_mapping:
            TaxonomyMapping({"env": self.__env,
                             "node-id-list": nodes_to_map,
                             "only-map-imported": self.__only_map_imported}).start()

    def __import_learningpaths(self, cli):
        timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
        links_file_name = "{}-learningpath-import-results.txt".format(timestamp)
        exceptions_file_name = "{}-learningpath-import-exceptions.log".format(timestamp)

        node_ids = self.__node_id_list if self.__node_id_list else self.__migration_cli.get_all_learningpathIds()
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
                    res = cli.import_learningpath(nid, self.__import_id)
                    links_otput.write("https://{}/node/{} - https://learningpath-frontend.{}.api.ndla.no/learningpaths/{}\n".format(source_host, nid, self.__env, res["id"]))
                    import_result.update_imported(nid)
                except Exception as e:
                    exceptions_output.write(json.dumps({"http://red.ndla.no/node/{}".format(nid): "{}".format(e)}, indent=2))
                    import_result.update_failed(nid)
                except KeyboardInterrupt:
                    break

        return import_result
