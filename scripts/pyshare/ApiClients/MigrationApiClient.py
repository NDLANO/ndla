import requests
import yaml

from ..ndla_utils import fail_with_message
from ..ndla_settings import remote_docker_config_folder

class MigrationApiClient:
    def get_migration_api_credentials(self):
        migration_yaml_file = "{}/migration-api.yml".format(remote_docker_config_folder)
        with open(migration_yaml_file, "r") as f:
            config = yaml.load(f)
            environment = {key: value for key, value in map(lambda x: x.split("="), config["migration-api"]["environment"])}
            return environment["USER"], environment["PASSWORD"]


    def get_resources_for_subject(self, subject_id):
        user, password = self.get_migration_api_credentials()
        response = requests.get("http://knowitapi.ndla.no/contents/fagresources/{}".format(subject_id),
                                auth=(user, password))
        json_response = response.json()
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve node ids from migration api. The error was: {}".format(str(json_response)))
        return json_response


    def get_all_subjects(self):
        user, password = self.get_migration_api_credentials()
        response = requests.get("http://knowitapi.ndla.no/contents/subjects", auth=(user, password))
        json_response = response.json()
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve node ids from migration api. The error was: {}".format(str(json_response)))
        return json_response


    def get_all_images(self):
        user, password = self.get_migration_api_credentials()
        response = requests.get("http://knowitapi.ndla.no/images", auth=(user, password))
        json_response = response.json()
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve images ids from migration api. The error was: {}".format(str(json_response)))
        return json_response

    def get_all_learningpathIds(self):
        user, password = self.get_migration_api_credentials()
        response = requests.get("http://knowitapi.ndla.no/learningpaths", auth=(user, password))
        json_response = response.json()
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve learningpath ids from migration api. The error was: {}".format(str(json_response)))
        return json_response

    def get_all_audios(self):
        raise Exception("Not implemented!")
