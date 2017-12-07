import json

import datetime

from ..ApiClients import LearningpathInternApiClient, MigrationApiClient
from ..ndla_utils import milestone_message, ProgressReport


class LearningpathImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__migration_cli = MigrationApiClient()

    def start(self):
        with LearningpathInternApiClient(self.__env) as cli:
            self.__import_learningpaths(cli)

    def __import_learningpaths(self, cli):
        timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
        exceptions_file_name = "{}-learningpath-import-exceptions.log".format(timestamp)

        node_ids = self.__migration_cli.get_all_learningpathIds()
        milestone_message("Importing {} learningpaths to {}".format(len(node_ids), self.__env))
        milestone_message("Writing exceptions log to {}".format(exceptions_file_name))

        progress = ProgressReport()
        with open(exceptions_file_name, "a") as exceptions_output:
            for nid in progress(node_ids):
                try:
                    cli.import_learningpath(nid)
                except Exception as e:
                    exceptions_output.write(json.dumps({"http://red.ndla.no/node/{}".format(nid): "{}".format(e)}, indent=2))
                except KeyboardInterrupt:
                    break
