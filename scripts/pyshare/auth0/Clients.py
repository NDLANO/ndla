import json

import yaml
from fabric.contrib.console import confirm

from .. import ndla_settings as settings
from ..ndla_utils import warning_message, info_message, milestone_message

class ClientGrant:
    def __init__(self, grant_api, scope, id=None):
        self.grant_api = grant_api
        self.scope = scope or []
        self.id = id

    def __repr__(self):
        return "(grant api: '{}', scope: '{}')".format(self.grant_api, list(map(str, set(self.scope))))

    def __str__(self):
        return self.__repr__()

    def __eq__(self, other):
        return isinstance(other, ClientGrant) and self.grant_api == other.grant_api and set(self.scope) == set(other.scope)

    def __hash__(self):
        return hash(self.__repr__())

class ClientDetail:
    def __init__(self, client_name, description, app_type, token_endpoint_auth_method, jwt_lifetime_seconds, jwt_alg, callbacks, allowed_logout_urls, \
                 allowed_cors_origins, grant_types, grant):
        self.name = client_name
        self.description = description
        self.app_type = app_type
        self.jwt_alg = jwt_alg
        self.jwt_lifetime_seconds = jwt_lifetime_seconds
        self.token_endpoint_auth_method = token_endpoint_auth_method
        self.grant_types = grant_types or []
        self.allowed_logout_urls = allowed_logout_urls or []
        self.callbacks = callbacks or []
        self.allowed_cors_origins = allowed_cors_origins or []
        self.grant = grant

    def __repr__(self):
        return "{}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}".format(self.name, self.description, self.app_type, self.jwt_alg, self.jwt_lifetime_seconds,
                                                                       self.token_endpoint_auth_method, self.grant_types, self.allowed_logout_urls, self.callbacks,
                                                                       self.allowed_cors_origins, self.grant)


class Clients:
    clients_url = "api/v2/clients"
    client_grants_url = "api/v2/client-grants"
    auth0 = None
    client_details = []
    kill_list_clients = None
    kill_list_client_grant = None
    registered_clients = []
    registered_client_grants = []

    def __init__(self, auth0):
        self.auth0 = auth0

    def config(self, dry_run, verbose):
        self.__read_clients_from_spec(settings.auth0_config_file)
        self.__validate_client_names()
        self.__get_registered_info()
        self.kill_list_clients = self.__create_kill_list_clients()
        self.kill_list_client_grant = self.__create_kill_list_client_grant()

        for unwanted_client in self.kill_list_clients:
            warning_message("Deleting client '{}'".format(unwanted_client.get('name')))
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                if not confirm("This will destroy '{}' and anyone dependent on it will have to alter their configuration. Be sure you know what you're doing. Continue?".format(
                        unwanted_client.get('name')), default=False):
                    milestone_message("Aborted deletion of '{}'".format(unwanted_client))
                    continue
                self.auth0.delete("{}/{}".format(self.clients_url, unwanted_client.get('client_id')))
        for unwanted_client_grant in self.kill_list_client_grant:
            warning_message("Deleting client_grant (client_id:{}, api_id:{})'".format(unwanted_client_grant.get('client_id'), unwanted_client_grant.get('audience')))
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                self.auth0.delete("{}/{}".format(self.client_grants_url, unwanted_client_grant.get('id')))

        self.__get_registered_info()

        for client in self.client_details:
            if not self.__client_exists(client) or not self.__client_correct(client, verbose):
                milestone_message("Client '{}' is misconfigured. Reconfiguring it.".format(client.name))
                if dry_run:
                    info_message("--- Dry run, not doing anything ---")
                else:
                    self.__update_info_from_specification(client)

    def __client_exists(self, client):
        if not self.__corresponding_registered_client(client):
            return False
        else:
            return True

    def __update_info_from_specification(self, client):
        registered_client = self.__corresponding_registered_client(client)
        if not registered_client:
            registered_client = self.__create_client(client)
        self.__update_client_from_specification(client, registered_client.get('client_id'))
        self.__update_client_grant_from_specification(client, registered_client.get('client_id'))

    def __create_client(self, client):
        milestone_message("Client '{}' not found. Creating it.".format(client.name))
        create_response = self.auth0.post("{}".format(self.clients_url), {"name": client.name})
        if not create_response.status_code == 201:
            raise Exception("Error creating client '{}'. Received status {} and response {}".format(
                client.name, create_response.status_code, create_response.json()))
        self.__get_registered_info()
        return self.__corresponding_registered_client(client)

    def __update_client_from_specification(self, client, client_id):
        update_client_response = self.auth0.patch("{}/{}".format(self.clients_url, client_id), {
                                                      "jwt_configuration": {
                                                          "lifetime_in_seconds": client.jwt_lifetime_seconds,
                                                          "alg": client.jwt_alg},
                                                      "description": client.description,
                                                      "app_type": client.app_type,
                                                      "token_endpoint_auth_method": client.token_endpoint_auth_method,
                                                      "callbacks": client.callbacks,
                                                      "allowed_logout_urls": client.allowed_logout_urls,
                                                      "allowed_origins": client.allowed_cors_origins,
                                                      "grant_types": client.grant_types
                                                  })
        if not update_client_response.status_code == 200:
            raise Exception("Error updating client '{}'. Received status {} and response {}".format(
                client.name, update_client_response.status_code, update_client_response.json()))
        milestone_message("Updated client '{}'".format(client.name))

    def __update_client_grant_from_specification(self, client, client_id):
        registered_client_grant = self.__corresponding_registered_client_grant(client_id)
        for registered_client_grant in registered_client_grant:
            self.auth0.delete("{}/{}".format(self.client_grants_url, registered_client_grant.id))

        for client_grant in client.grant:
            response = self.auth0.post(self.client_grants_url, {
                                           "client_id": client_id,
                                           "audience": client_grant.grant_api,
                                           "scope": client_grant.scope
                                       })
            if not response.status_code == 201:
                raise Exception("Error creating client_grant for '{}'. Received status {} and response {}".format(client.name, response.status_code, response.json()))
        milestone_message("(Re)created client grant for '{}'".format(client.name))

    def __client_correct(self, client, verbose=False):
        if not self.__client_exists(client):
            return False
        registered_client = self.__corresponding_registered_client(client)

        app_type_matches = registered_client.get("app_type") == client.app_type
        description_matches = registered_client.get("description") == client.description
        jwt_lifetime_matches = registered_client.get("jwt_configuration").get("lifetime_in_seconds") == client.jwt_lifetime_seconds
        jwt_alg_matches = registered_client.get("jwt_configuration").get("alg") == client.jwt_alg
        callbacks_matches = set(registered_client.get("callbacks", [])) == set(client.callbacks)
        allowed_logout_urls_matches = set(registered_client.get("allowed_logout_urls", [])) == set(client.allowed_logout_urls)
        allowed_cors_origins_matches = set(registered_client.get("allowed_origins", [])) == set(client.allowed_cors_origins)
        grant_types_matches = set(registered_client.get("grant_types", [])) == set(client.grant_types)
        token_endpoint_auth_method_matches = registered_client.get("token_endpoint_auth_method") == client.token_endpoint_auth_method

        registered_client_grant = self.__corresponding_registered_client_grant(registered_client.get("client_id"))
        #print client.name, ": Is", registered_client_grant, "==", client.grant, "?", registered_client_grant == client.grant
        client_grant_matches = registered_client_grant == client.grant

        all_match = description_matches and client_grant_matches and jwt_lifetime_matches and jwt_alg_matches and app_type_matches \
                    and callbacks_matches and allowed_logout_urls_matches and grant_types_matches and token_endpoint_auth_method_matches \
                    and allowed_cors_origins_matches

        if verbose and not all_match:
            if not app_type_matches:
                self.__print_discrepancy(client.name, "App_type", client.app_type, registered_client.get("app_type"))
            if not description_matches:
                self.__print_discrepancy(client.name, "Description", client.description, registered_client.get("description"))
            if not jwt_lifetime_matches:
                self.__print_discrepancy(client.name, "Jwt_lifetime_seconds", client.jwt_lifetime_seconds, registered_client.get("jwt_configuration").get("lifetime_in_seconds"))
            if not jwt_alg_matches:
                self.__print_discrepancy(client.name, "Jwt_alg", client.jwt_alg, registered_client.get("jwt_configuration").get("alg"))
            if not callbacks_matches:
                self.__print_discrepancy(client.name, "Callbacks", client.callbacks, registered_client.get("callbacks"))
            if not allowed_logout_urls_matches:
                self.__print_discrepancy(client.name, "Allowed_logout_urls", client.allowed_logout_urls, registered_client.get("allowed_logout_urls"))
            if not allowed_cors_origins_matches:
                self.__print_discrepancy(client.name, "Allowed_cors_origins", client.allowed_cors_origins, registered_client.get("allowed_origins"))
            if not grant_types_matches:
                self.__print_discrepancy(client.name, "Grant_types", client.grant_types, registered_client.get("grant_types"))
            if not token_endpoint_auth_method_matches:
                self.__print_discrepancy(client.name, "Token_endpoint_auth_method", client.token_endpoint_auth_method, registered_client.get("token_endpoint_auth_method"))
            if not client_grant_matches:
                self.__print_discrepancy(client.name, "Client_grant", client.grant, registered_client_grant)

        return all_match

    def __print_discrepancy(self, client_name, value, specified, registered):
        print("{} for client {} misconfigured.".format(value, client_name))
        print("  Registered value: '{}'".format(registered))
        print("  Specified value : '{}'".format(specified))

    def __corresponding_registered_client(self, client):
        registered_client = [reg_client for reg_client in self.registered_clients if reg_client.get("name") == client.name]
        if not registered_client:
            return None
        else:
            return registered_client[0]

    def __corresponding_registered_client_grant(self, client_id):
        registered_grants = set()
        for grant in self.registered_client_grants:
            if grant.get("client_id") != client_id:
                continue
            registered_grants.add(ClientGrant(grant["audience"], grant["scope"], grant["id"]))
        return registered_grants

    def __get_registered_info(self):
        registered_clients_response = self.auth0.get("{}".format(self.clients_url))
        if not registered_clients_response.status_code == 200:
            raise Exception("Error getting registered clients. Received status {} and response {}".format(
                registered_clients_response.status_code, registered_clients_response.json()))
        self.registered_clients = registered_clients_response.json()

        registered_client_grants_response = self.auth0.get(self.client_grants_url)
        if not registered_client_grants_response.status_code == 200:
            raise Exception("Error getting registered client grants. Received status {} and response {}".format(
                registered_client_grants_response.status_code, registered_client_grants_response.json()))
        self.registered_client_grants = registered_client_grants_response.json()

    def __read_clients_from_spec(self, file):
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["clients"]:
                clients = dict(yml["clients"])
                for client_name in clients.keys():
                    item = clients[client_name]
                    name = item.get("name")
                    description = item.get("description")
                    app_type = item.get("app_type")
                    token_endpoint_auth_method = item.get("token_endpoint_auth_method")
                    jwt_lifetime_seconds = item.get("jwt_lifetime_seconds")
                    jwt_alg = item.get("jwt_alg")
                    callbacks = item.get("callbacks")
                    allowed_logout_urls = item.get("allowed_logout_urls")
                    grant_types = item.get("grant_types")
                    allowed_cors_origins = item.get("allowed_cors_origins")

                    client_grant = { ClientGrant(i["grant_api"], i.get("scope", [])) for i in item.get("grants", []) }
                    self.client_details.append(
                        ClientDetail(name, description, app_type, token_endpoint_auth_method, jwt_lifetime_seconds, jwt_alg, callbacks, allowed_logout_urls, allowed_cors_origins,
                                     grant_types, client_grant))

    def __validate_client_names(self):
        for client in self.client_details:
            if ' ' in client.name:
                raise Exception("Client name is not allowed to contain blanks. ({})".format(client.name))

    def __create_kill_list_clients(self):
        default_clients = ['All Applications', 'Default App']  # Should not be killed
        client_spec_names = [client.name for client in self.client_details]

        registered_clients_response = self.auth0.get("{}?fields=name,client_id".format(self.clients_url))
        if not registered_clients_response.status_code == 200:
            raise Exception("Error getting registered clients. Received status {} and response {}".format(
                registered_clients_response.status_code, registered_clients_response.json()))

        deletable_clients = [client for client in registered_clients_response.json() if
                             not client.get('name') in default_clients and not client.get('name') in client_spec_names]

        return deletable_clients

    def __create_kill_list_client_grant(self):
        deletable_client_grant = []
        client_ids = [reg_client.get('client_id') for reg_client in self.registered_clients]
        audience_ids = [client_grant.grant_api for client_detail in self.client_details for client_grant in client_detail.grant]
        audience_ids.append("https://ndla.eu.auth0.com/api/v2/")  # Management api, should not be killed
        for client_grant in self.registered_client_grants:
            if client_grant.get('client_id') not in client_ids or client_grant.get('audience') not in audience_ids:
                deletable_client_grant.append(client_grant)
        return deletable_client_grant

    def print_config(self):
        clients_response = self.auth0.get(self.clients_url).json()
        print "Clients:"
        print json.dumps(clients_response)

        grant_response = self.auth0.get(self.client_grants_url).json()
        print
        print "Client grant:"
        print json.dumps(grant_response)
