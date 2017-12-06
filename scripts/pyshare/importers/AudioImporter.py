from time import sleep

from ..ApiClients import MigrationApiClient, AudioApiInternClient
from ..ndla_utils import milestone_message, ProgressReport


class AudioImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__migration_cli = MigrationApiClient()
        self.__node_id = settings["node_id"]

    def start(self):
        with AudioApiInternClient(self.__env) as cli:
            self.__import_audios(cli)

    def __import_audios(self, cli):
        sleep_value = 0.1
        if self.__node_id is None:
            audio_ids = self.__migration_cli.get_all_images()
        else:
            audio_ids = [self.__node_id]
        milestone_message("Importing {} audios to {}.".format(len(audio_ids), self.__env))
        milestone_message("Sleeping {} seconds between each import".format(sleep_value))

        exceptions = []
        progress = ProgressReport()
        for audio_id in progress(audio_ids):
            try:
                cli.import_audio(audio_id)
            except Exception as e:
                exceptions += e
            except KeyboardInterrupt:
                break

            sleep(sleep_value)

        with open('output.tmp', 'w') as outfile:
            for exception in exceptions:
                outfile.write(exception)
            milestone_message("Wrote {} exceptions to {}".format(len(exceptions), outfile.name))
