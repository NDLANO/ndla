import json

import yaml
from fabric.contrib.console import confirm

from .. import ndla_settings as settings
from ..ndla_utils import warning_message, info_message, milestone_message


class ClientDetail:
    name = None

    def __init__(self, client_name, app_type, jwt_lifetime_seconds, jwt_alg):
        self.app_type = app_type
        self.jwt_alg = jwt_alg
        self.jwt_lifetime_seconds = jwt_lifetime_seconds
        self.name = client_name


class Clients:
    clients_base_url = "api/v2/clients"
    auth0 = None
    client_specification = None
    kill_list = None
    registered_client = None

    def __init__(self, auth0):
        self.auth0 = auth0

    def config(self, dry_run):
        self.__read_clients_from_spec()
        self.__get_registered_client()
        self.kill_list = self.__create_kill_list()

        for unwanted_client in self.kill_list:
            warning_message("Deleting client {}".format(unwanted_client.get('name')))
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                if not confirm("This will destroy {} and anyone dependent on it will have to alter their configuration. Be sure you know what you're doing. Continue?".format(
                        unwanted_client.get('name')), default=False):
                    milestone_message("Aborted deletion of {}".format(unwanted_client))
                    continue
                self.auth0.delete("{}/{}".format(self.clients_base_url, unwanted_client.get('client_id')))

        self.__get_registered_client()

        if not self.__client_correct():
            milestone_message("Configuration of specified client is missing or incorrect. Updating it.")
            self.__update_client_from_specification()

    def __update_client_from_specification(self):
        if not self.registered_client:
            milestone_message("Client {} not found. Creating it.".format(self.client_specification.name))
            create_response = self.auth0.post("{}".format(self.clients_base_url), {"name": self.client_specification.name})

            if not create_response.status_code == 201:
                raise Exception("Error creating client {}. Received status {} and response {}".format(
                    self.client_specification.name, create_response.status_code, create_response.json()))

            self.__get_registered_client()

        update_client_response = self.auth0.patch("{}/{}".format(self.clients_base_url, self.registered_client.get('client_id')),
                                                  {"jwt_configuration": {
                                                      "lifetime_in_seconds": self.client_specification.jwt_lifetime_seconds,
                                                      "alg": self.client_specification.jwt_alg},
                                                      "app_type": self.client_specification.app_type
                                                  })

        if not update_client_response.status_code == 200:
            raise Exception("Error updating client {}. Received status {} and response {}".format(
                self.client_specification.name, update_client_response.status_code, update_client_response.json()))

        milestone_message("Updated client {}".format(self.registered_client.get('name')))

    def __client_correct(self):
        if not self.registered_client:
            return False

        app_type_matches = self.registered_client.get("app_type") == self.client_specification.app_type
        jwt_lifetime_matches = self.registered_client.get("jwt_configuration").get("lifetime_in_seconds") == self.client_specification.jwt_lifetime_seconds
        jwt_alg_matches = self.registered_client.get("jwt_configuration").get("alg") == self.client_specification.jwt_alg

        return jwt_lifetime_matches and jwt_alg_matches and app_type_matches

    def __get_registered_client(self):
        registered_clients_response = self.auth0.get("{}".format(self.clients_base_url))

        if not registered_clients_response.status_code == 200:
            raise Exception("Error getting registered client {}. Received status {} and response {}".format(
                self.client_specification.name, registered_clients_response.status_code, registered_clients_response.json()))

        for client in registered_clients_response.json():
            if client.get('name') == self.client_specification.name:
                self.registered_client = client

    def __read_clients_from_spec(self):
        with open(settings.auth0_config_file, 'r') as stream:
            yml = yaml.load(stream)
            if yml:
                data = dict(yml)
                client_name = data.get("client_name")
                app_type = data.get("app_type")
                jwt_lifetime_seconds = data.get("jwt_lifetime_seconds")
                jwt_alg = data.get("jwt_alg")
                self.client_specification = ClientDetail(client_name, app_type, jwt_lifetime_seconds, jwt_alg)

    def __create_kill_list(self):
        default_clients = ['All Applications', 'NDLA Management Client', 'Default App', 'NDLA Default Client']  # Should not be killed

        registered_clients_response = self.auth0.get("{}?fields=name,client_id".format(self.clients_base_url))
        if not registered_clients_response.status_code == 200:
            raise Exception("Error getting registered client {}. Received status {} and response {}".format(
                self.client_specification.name, registered_clients_response.status_code, registered_clients_response.json()))

        deletable_clients = [client for client in registered_clients_response.json() if
                             not client.get('name') in default_clients and not client.get('name') == self.client_specification.name]

        return deletable_clients

    def print_config(self):
        clients_response = self.auth0.get("{}?fields=name,client_id,token_endpoint_auth_method".format(self.clients_base_url)).json()
        #clients_response = self.auth0.get(self.clients_base_url).json()
        print json.dumps(clients_response)
