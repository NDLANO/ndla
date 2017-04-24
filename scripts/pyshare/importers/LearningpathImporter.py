import requests

from ..ssh_utils import NDLASSHTunnel
from ..ndla_utils import milestone_message

class LearningpathImporter:
    def __init__(self, settings):
        self.__env = settings["env"]

    def start(self):
        if self.__env == "local":
            self.__import_learningpaths('localhost', 30008)
        else:
            with NDLASSHTunnel(self.__env, 'learningpath-api', 'localhost', 80) as tunnel:
                self.__import_learningpaths(tunnel.local_bind_address, tunnel.local_bind_port)

    def __import_learningpaths(self, host, port):
        milestone_message("Importing learningpaths to {}. This may take a few minutes".format(self.__env, host, port))
        response = requests.post("http://{}:{}/intern/import".format(host, port))

        if response.status_code != 200:
            print "Failed to import learningpaths ({})".format(response.status_code)
        else:
            milestone_message("Successfully imported {} learningpaths".format(len(response.json())))

