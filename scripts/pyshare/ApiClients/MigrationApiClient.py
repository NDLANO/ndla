import requests
from ruamel import yaml
from os import environ

from ..ndla_utils import fail_with_message
from ..ndla_settings import runtime_env, remote_docker_config_folder, migration_db_source


class MigrationApiClient:
    def __init__(self):
        self.credentials = self.get_migration_api_credentials()

    def get(self, path, timeout=None):
        return requests.get("http://knowitapi.ndla.no{}".format(path), params={'db-source':migration_db_source}, auth=self.credentials, timeout=timeout)

    @staticmethod
    def get_migration_api_credentials():
        if runtime_env == "local":
            migration_yaml_file = "{}/migration-api.yml".format(remote_docker_config_folder)
            with open(migration_yaml_file, "r") as f:
                config = yaml.safe_load(f)
                environment = {key: value for key, value in [x.split("=") for x in config["migration-api"]["environment"]]}
                return environment["USER"], environment["PASSWORD"]
        else:
            return environ.get("MIGRATION_USER", "knowit-migration"), environ.get("MIGRATION_PASSWORD")

    def get_resources_for_subject(self, subject_id):
        response = self.get("/contents/fagresources/{}".format(subject_id))
        if response.status_code != 200:
            fail_with_message(
                "Failed to retrieve node ids for sunject {} from migration api. The error was: {}".format(subject_id, response.text))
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
                "Failed to retrieve learningpath ids from migration api. The error was: {}".format(
                    str(response.json())))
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
                "Failed to retrieve learningpath ids from migration api. The error was: {}".format(str(response.json()))
            )
        return response.json()["nodeType"]

    def get_node_type_and_id(self, node_id):
        if not node_id.isdigit():
            return None, None

        response = self.get("/contents/{}".format(node_id))
        if response.status_code == 404:
            return None, None
        elif response.status_code != 200:
            fail_with_message("Failed to retrieve node with id: '{}' from migration-api. The error was: {}"
                              .format(str(node_id), str(response.json())))
        main_nid = next((x["nid"] for x in response.json()["contents"] if x["nid"] == x["tnid"] or x["tnid"] == "0"), None)
        node_type = response.json()["nodeType"]
        return node_type, main_nid

    def get_package_id(self, node_id):
        if not node_id.isdigit():
            return None

        response = self.get("/learningpaths/{}".format(node_id))
        if response.status_code == 404:
            return None
        elif response.status_code != 200:
            fail_with_message("Failed to retrieve package node with id: '{}' from migration-api. "
                              "The error was: {}".format(str(node_id), str(response.json())))

        package_id = response.json()["mainPackage"]["packageId"]
        return package_id

    def get_subjects_for_node(self, node_id):
        if not node_id.isdigit():
            return None

        response = self.get("/contents/subjectfornode/{}".format(node_id))
        if response.status_code == 404:
            return None
        elif response.status_code != 200:
            fail_with_message("Failed to retrieve subjects for node with id: '{}' from migration-api. "
                              "The error was: {}".format(str(node_id), str(response.json())))

        return response.json()
