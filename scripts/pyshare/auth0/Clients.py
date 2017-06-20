import json

import yaml
from fabric.contrib.console import confirm

from .. import ndla_settings as settings
from ..ndla_utils import warning_message, info_message, milestone_message


class ClientDetail:
    name = None

    def __init__(self, client_name):
        self.name = client_name


class Clients:
    clients_base_url = "api/v2/clients"
    auth0 = None
    client_specification = None
    kill_list = None

    def __init__(self, auth0):
        self.auth0 = auth0

    def config(self, dry_run):
        self.__read_clients_from_spec()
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

#    def __client_correct(self, client):
#        client_response = self.auth0.get("https://ndla.eu.auth0.com/api/v2/clients?fields=name")

    def __read_clients_from_spec(self):
        with open(settings.auth0_config_file, 'r') as stream:
            yml = yaml.load(stream)
            if yml:
                data = dict(yml)
                client_name = data.get("client_name")
                self.client_specification = ClientDetail(client_name)

    def __create_kill_list(self):
        default_clients = ['All Applications', 'NDLA Management Client', 'Default App', 'NDLA Default Client']  # Should not be killed

        registered_clients = self.auth0.get("{}?fields=name,client_id".format(self.clients_base_url)).json()

        deletable_clients = [client for client in registered_clients if not client.get('name') in default_clients and not client.get('name') == self.client_specification.name]

        return deletable_clients

    def print_config(self):
        clients_response = self.auth0.get("{}?fields=name,client_id".format(self.clients_base_url)).json()
        # clients_response = self.auth0.get(self.clients_base_url).json()
        print json.dumps(clients_response)
