from ..ndla_utils import milestone_message, error_message
from ..ApiClients import LearningpathInternApiClient

class LearningpathImporter:
    def __init__(self, settings):
        self.__env = settings["env"]

    def start(self):
        with LearningpathInternApiClient(self.__env) as cli:
            milestone_message("Importing learningpaths to {}. This may take a few minutes".format(self.__env))

            response = cli.import_learningpaths()
            if not response.status_code == 200:
                error_message("Failed to import learningpaths ({})".format(response.status_code))
            else:
                milestone_message("Successfully imported {} learningpaths".format(len(response.json())))

