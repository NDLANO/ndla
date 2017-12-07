from time import sleep

from ..ApiClients import MigrationApiClient, ImageApiInternClient
from ..ndla_utils import milestone_message, ProgressReport


class ImageImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__migration_cli = MigrationApiClient()
        self.__node_id = settings["node_id"]

    def start(self):
        with ImageApiInternClient(self.__env) as cli:
            self.__import_images(cli)

    def __import_images(self, cli):
        sleep_value = 0.1
        if self.__node_id is None:
            image_ids = self.__migration_cli.get_all_images()
        else:
            image_ids = [self.__node_id]
        milestone_message("Importing {} images to {}.".format(len(image_ids), self.__env))
        milestone_message("Sleeping {} seconds between each import".format(sleep_value))

        exceptions = []
        progress = ProgressReport()
        for image_id in progress(image_ids):
            try:
                cli.import_image(image_id)
            except Exception as e:
                exceptions += e
            except KeyboardInterrupt:
                break

            sleep(sleep_value)

        with open('output.tmp', 'w') as outfile:
            for exception in exceptions:
                outfile.write(exception)
            milestone_message("Wrote {} exceptions to {}".format(len(exceptions), outfile.name))
