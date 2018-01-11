import requests
import yaml

from ..ndla_utils import fail_with_message
from ..ndla_settings import remote_docker_config_folder

class MigrationApiClient:
    def __init__(self):
        self.credentials = self.get_migration_api_credentials()

    def get(self, path):
        return requests.get("http://knowitapi.ndla.no{}".format(path), auth=self.credentials)

    def get_migration_api_credentials(self):
        migration_yaml_file = "{}/migration-api.yml".format(remote_docker_config_folder)
        with open(migration_yaml_file, "r") as f:
            config = yaml.load(f)
            environment = {key: value for key, value in map(lambda x: x.split("="), config["migration-api"]["environment"])}
            return environment["USER"], environment["PASSWORD"]


    def get_resources_for_subject(self, subject_id):
        response = self.get("/contents/fagresources/{}".format(subject_id))
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve node ids from migration api. The error was: {}".format(str(response.json())))
        return response.json()


    def get_all_subjects(self):
        response = self.get("/contents/subjects")
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve node ids from migration api. The error was: {}".format(str(response.json())))
        return response.json()


    def get_all_images(self):
        response = self.get("/images")
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve images ids from migration api. The error was: {}".format(str(response.json())))
        return response.json()

    def get_all_learningpathIds(self):
        response = self.get("/learningpaths")
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve learningpath ids from migration api. The error was: {}".format(str(response.json())))
        return response.json()

    def get_all_audios(self):
        raise Exception("Not implemented!")

    def get_node_type(self, node_id):
        if not node_id.isdigit():
            return None

        response = self.get("/contents/type/{}".format(node_id))
        if response.status_code == 404:
            return None
        elif response.status_code != 200:
            fail_with_message(
                "Failed to retrieve learningpath ids from migration api. The error was: {}".format(str(response.json())))
        return response.json()["nodeType"]
