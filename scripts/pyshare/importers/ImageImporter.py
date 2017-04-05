from time import sleep
import requests

from .MigrationApiClient import MigrationApiClient
from ..ssh_utils import NDLASSHTunnel
from ..ndla_utils import milestone_message, ProgressReport

class ImageImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__migration_cli = MigrationApiClient()

    def start(self):
        if self.__env == "local":
            self.__import_images('localhost', 30001)
        else:
            with NDLASSHTunnel(self.__env, 'image-api', 'localhost', 80) as tunnel:
                self.__import_images(tunnel.local_bind_address, tunnel.local_bind_port)


    def __import_image(self, node_id, host, port, num_retries=1):
        url = "http://{}:{}/intern/import/{}".format(host, port, node_id)

        for i in range(0, num_retries + 1):
            response = requests.post(url)
            if response.status_code == 200:
                return response.json()
        raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
            node_id, response.status_code, response.text))


    def __import_images(self, host, port):
        sleep_value = 0.1
        image_ids = self.__migration_cli.get_all_images()
        milestone_message("Importing {} images to {}. ({}:{})".format(len(image_ids), self.__env, host, port))
        milestone_message("Sleeping {} seconds between each import".format(sleep_value))
        progress = ProgressReport(len(image_ids))

        exceptions = []
        for image_id in image_ids:
            try:
                self.__import_image(image_id, host, port)
                progress.processed_one()
            except Exception as e:
                exceptions += e
            except KeyboardInterrupt:
                break

            sleep(sleep_value)

        with open('output.tmp', 'w') as outfile:
            for exception in exceptions:
                outfile.write(exception)
            milestone_message("Wrote {} exceptions to {}".format(len(exceptions), outfile.name))
