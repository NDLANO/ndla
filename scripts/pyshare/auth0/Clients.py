import json

import yaml
from fabric.contrib.console import confirm

from .. import ndla_settings as settings
from ..ndla_utils import warning_message, info_message, milestone_message


class ClientDetail:
    def __init__(self, client_name, app_type, token_endpoint_auth_method, jwt_lifetime_seconds, jwt_alg, callbacks, allowed_logout_urls, grant_types):
        self.name = client_name
        self.app_type = app_type
        self.jwt_alg = jwt_alg
        self.jwt_lifetime_seconds = jwt_lifetime_seconds
        self.token_endpoint_auth_method = token_endpoint_auth_method
        self.grant_types = grant_types or []
        self.allowed_logout_urls = allowed_logout_urls or []
        self.callbacks = callbacks or []

    def __str__(self):
        return "{}, {}, {}, {}, {}, {}, {}, {}".format(self.name, self.app_type, self.jwt_alg, self.jwt_lifetime_seconds, self.token_endpoint_auth_method, self.grant_types,
                                                       self.allowed_logout_urls, self.callbacks)


def noneable_set(noneable_list):
    if noneable_list:
        return set(noneable_list)
    else:
        return None


class Clients:
    clients_base_url = "api/v2/clients"
    auth0 = None
    client_specs = []
    kill_list = None
    registered_clients = []

    def __init__(self, auth0):
        self.auth0 = auth0

    def config(self, dry_run):
        self.__read_clients_from_spec(settings.auth0_config_file)
        self.__get_registered_clients()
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

        self.__get_registered_clients()

        for client in self.client_specs:
            if not self.__client_correct(client):
                milestone_message("Client {} is misconfigured. Reconfiguring it.".format(client.name))
                if dry_run:
                    info_message("--- Dry run, not doing anything ---")
                else:
                    milestone_message("Configuration of specified client is missing or incorrect. Updating it.")
                    self.__update_client_from_specification(client)

    def __update_client_from_specification(self, client):
        registered_client = self.__corresponding_registered_client(client)
        if not registered_client:
            milestone_message("Client {} not found. Creating it.".format(client.name))
            create_response = self.auth0.post("{}".format(self.clients_base_url), {"name": client.name})

            if not create_response.status_code == 201:
                raise Exception("Error creating client {}. Received status {} and response {}".format(
                    client.name, create_response.status_code, create_response.json()))

            self.__get_registered_clients()
            registered_client = self.__corresponding_registered_client(client)

        update_client_response = self.auth0.patch("{}/{}".format(self.clients_base_url, registered_client.get('client_id')),
                                                  {
                                                      "jwt_configuration": {
                                                          "lifetime_in_seconds": client.jwt_lifetime_seconds,
                                                          "alg": client.jwt_alg},
                                                      "app_type": client.app_type,
                                                      "token_endpoint_auth_method": client.token_endpoint_auth_method,
                                                      "callbacks": client.callbacks,
                                                      "allowed_logout_urls": client.allowed_logout_urls,
                                                      "grant_types": client.grant_types
                                                  })

        if not update_client_response.status_code == 200:
            raise Exception("Error updating client {}. Received status {} and response {}".format(
                client.name, update_client_response.status_code, update_client_response.json()))

        milestone_message("Updated client {}".format(registered_client.get('name')))

    def __client_correct(self, client):
        registered_client = self.__corresponding_registered_client(client)
        if not registered_client:
            return False

        app_type_matches = registered_client.get("app_type") == client.app_type
        jwt_lifetime_matches = registered_client.get("jwt_configuration").get("lifetime_in_seconds") == client.jwt_lifetime_seconds
        jwt_alg_matches = registered_client.get("jwt_configuration").get("alg") == client.jwt_alg
        callbacks_matches = noneable_set(registered_client.get("callbacks")) == noneable_set(client.callbacks)
        allowed_logout_urls_matches = noneable_set(registered_client.get("allowed_logout_urls")) == noneable_set(client.allowed_logout_urls)
        grant_types_matches = noneable_set(registered_client.get("grant_types")) == noneable_set(client.grant_types)
        token_endpoint_auth_method_matches = registered_client.get("token_endpoint_auth_method") == client.token_endpoint_auth_method

        return jwt_lifetime_matches and jwt_alg_matches and app_type_matches and callbacks_matches and allowed_logout_urls_matches and grant_types_matches and token_endpoint_auth_method_matches

    def __corresponding_registered_client(self, client):
        registered_client = [reg_client for reg_client in self.registered_clients if reg_client.get("name") == client.name]
        if not registered_client:
            return None
        else:
            return registered_client[0]

    def __get_registered_clients(self):
        registered_clients_response = self.auth0.get("{}".format(self.clients_base_url))

        if not registered_clients_response.status_code == 200:
            raise Exception("Error getting registered clients. Received status {} and response {}".format(
                registered_clients_response.status_code, registered_clients_response.json()))

        self.registered_clients = registered_clients_response.json()

    def __read_clients_from_spec(self, file):
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml:
                clients = dict(yml)
                for client_name in clients.keys():
                    item = clients[client_name]
                    name = item.get("name")
                    app_type = item.get("app_type")
                    token_endpoint_auth_method = item.get("token_endpoint_auth_method")
                    jwt_lifetime_seconds = item.get("jwt_lifetime_seconds")
                    jwt_alg = item.get("jwt_alg")
                    callbacks = item.get("callbacks")
                    allowed_logout_urls = item.get("allowed_logout_urls")
                    grant_types = item.get("grant_types")
                    self.client_specs.append(ClientDetail(name, app_type, token_endpoint_auth_method, jwt_lifetime_seconds, jwt_alg, callbacks, allowed_logout_urls, grant_types))

    def __create_kill_list(self):
        default_clients = ['All Applications', 'NDLA Management Client', 'Default App', 'NDLA Default Client']  # Should not be killed
        client_spec_names = [client.name for client in self.client_specs]

        registered_clients_response = self.auth0.get("{}?fields=name,client_id".format(self.clients_base_url))
        if not registered_clients_response.status_code == 200:
            raise Exception("Error getting registered clients. Received status {} and response {}".format(
                registered_clients_response.status_code, registered_clients_response.json()))

        deletable_clients = [client for client in registered_clients_response.json() if
                             not client.get('name') in default_clients and not client.get('name') in client_spec_names]

        return deletable_clients

    def print_config(self):
        # clients_response = self.auth0.get("{}?fields=name,client_id,token_endpoint_auth_method".format(self.clients_base_url)).json()
        clients_response = self.auth0.get(self.clients_base_url).json()
        print json.dumps(clients_response)
