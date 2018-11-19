import os
import subprocess
import json

from .. import ndla_settings as settings
from ..ApiClientWithAuth import ApiClientWithAuth
from ..ndla_utils import cd, error_message


class Auth0(ApiClientWithAuth):
    class ResourceServer():
        def __init__(self, client):
            self.client = client

        def create(self, identifier, name):
            resp = self.client.post("/api/v2/resource-servers", data={
                "identifier": identifier,
                "name": name,
            })
            if resp.status_code != 201:
                raise Exception("Error creating api '{}'. Received status {} and response {}".format(name, resp.status_code, resp.json()))

        def update(self, id, name, signing_alg, skip_consent_for_verifiable_first_party_clients, allow_offline_access, token_lifetime, scopes):
            resp = self.client.patch("/api/v2/resource-servers/{id}".format(id=id), {
                       "name": name,
                       "signing_alg": signing_alg,
                       "skip_consent_for_verifiable_first_party_clients": skip_consent_for_verifiable_first_party_clients,
                       "allow_offline_access": allow_offline_access,
                       "token_lifetime": token_lifetime,
                       "scopes": scopes,
                   })
            if not resp.status_code == 201:
                raise Exception("Error updating resource server '{}'. Received status {} and response {}".format(
                    name, resp.status_code, resp.json()))

        def get_all(self):
            resp = self.client.get("/api/v2/resource-servers")
            if resp.status_code != 200:
                raise Exception("Error getting registered apis. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        def delete(self, id):
            resp = self.client.delete("/api/v2/resource-servers/{id}".format(id=id))
            if resp.status_code != 204:
                raise Exception("Error deleting resource server. Received status {} and reponse {}".format(resp.status_code, resp.json()))

    class Clients():
        def __init__(self, client):
            self.client = client

        def get_all(self, fields=None):
            params = {}
            if fields:
                params["fields"] = ",".join(fields)

            resp = self.client.get("/api/v2/clients", params=params)
            if resp.status_code != 200:
                raise Exception("Error fetching clients. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        def delete(self, client_id):
            resp = self.client.delete("/api/v2/clients/{id}".format(id=client_id))
            if resp != 204:
                raise Exception("Error deleting client. Received status {} and response {}".format(resp.status_code, resp.json()))

        def create(self, name):
            resp = self.client.post("/api/v2/clients", data={"name": name})
            if resp.status_code != 201:
                raise Exception("Error creating client '{}'. Received status {} and response {}".format(name, resp.status_code, resp.json()))

        def update(self, client_id, jwt_lifetime_seconds, jwt_algorithm, description, app_type, token_endpoint_auth_method, callbacks, allowed_logout_urls, allowed_cors_origins, grant_types):
            resp = self.client.patch("/api/v2/clients/{id}".format(client_id), {
                "jwt_configuration": {
                    "lifetime_in_seconds": jwt_lifetime_seconds,
                    "alg": jwt_algorithm},
                "description": description,
                "app_type": app_type,
                "token_endpoint_auth_method": token_endpoint_auth_method,
                "callbacks": callbacks,
                "allowed_logout_urls": allowed_logout_urls,
                "allowed_origins": allowed_cors_origins,
                "grant_types": grant_types
            })
            if resp.status_code != 200:
                raise Exception("Error updating client '{}'. Received status {} and response {}".format(
                    client_id, resp.status_code, resp.json()))

    class ClientGrants():
        def __init__(self, client):
            self.client = client

        def get_all(self):
            resp = self.client.get("/api/v2/client-grants")
            if resp.status_code != 200:
                raise Exception("Error fetching client grants. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        def create(self, client_id, grant_api, scope):
            resp = self.client.post("/api/v2/client-grants", data={
                "client_id": client_id,
                "audience": grant_api,
                "scope": scope
            })
            if not resp.status_code == 201:
                raise Exception("Error creating client_grant for '{}'. Received status {} and response {}".format(client_id, resp.status_code, resrespp.json()))

        def delete(self, client_grant_id):
            resp = self.client.delete("/api/v2/client-grants/{id}".format(id=client_grant_id))
            if resp != 204:
                raise Exception("Error deleting client grant. Received status {} and response {}".format(resp.status_code, resp.json()))

    class Rules():
        def __init__(self, client):
            self.client = client

        def __url(self, id=None):
            if id:
                return "/api/v2/rules/{id}".format(id=id)
            return "/api/v2/rules"

        def get_all(self):
            resp = self.client.get(self.__url())
            if resp.status_code != 200:
                raise Exception("Error getting registered rules. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        def delete(self, rule_id):
            resp = self.client.delete(self.__url(rule_id))
            if resp.status_code != 204:
                raise Exception("Error deleting rule with id {}. Received status {} and response {}".format(rule_id, resp.status_code, resp.json()))

        def create(self, name, script, order, enabled=True):
            resp = self.client.post(self.__url(), {
                "name": name,
                "script": script,
                "order": order,
                "enabled": enabled
            })
            if resp.status_code != 201:
                raise Exception("Error creating rule '{}'. Received status {} and response {}".format(name, resp.status_code, resp.json()))

    def __init__(self, management_audience, base_url, env):
        secrets = self.__read_secrets(env)
        ApiClientWithAuth.__init__(self, base_url, secrets["management_client_id"], secrets["management_client_secret"], management_audience, base_url)
        self.resource_server = self.ResourceServer(self)
        self.clients = self.Clients(self)
        self.client_grants = self.ClientGrants(self)
        self.rules = self.Rules(self)

    def __read_secrets(self, env):
        filepath = "scripts/pyshare/auth0/auth0_management_secrets.json"
        with cd(settings.ndla_deploy_path):
            try:
                content = subprocess.check_output("blackbox_cat {}".format(filepath), shell=True, stderr=open(os.devnull, 'w'), close_fds=True)
            except subprocess.CalledProcessError as e:
                error_message("Got error when trying to access blackbox. You have it installed? (see the Secrets section of ReadMe.md for details)")
                raise e

        return json.loads(content)[env]
