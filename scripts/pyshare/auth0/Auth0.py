import os
import subprocess
import json
from ratelimit import limits, sleep_and_retry

from .. import ndla_settings as settings
from ..ApiClientWithAuth import ApiClientWithAuth
from ..ndla_utils import cd, error_message


class RateLimiter:
    @classmethod
    def with_rate_limiter(cls, client, ratelimiter):
        for key in cls.__dict__.keys():
            func_to_be_wrapped = cls.__dict__[key]
            if getattr(func_to_be_wrapped, "ratelimit_me", False):
                setattr(cls, key, sleep_and_retry(ratelimiter(func_to_be_wrapped)))

        return cls(client)


def _ratelimit_me(func):
    func.ratelimit_me = True
    return func


class Auth0(ApiClientWithAuth):
    class ResourceServer(RateLimiter):
        def __init__(self, client):
            self.client = client

        @_ratelimit_me
        def create(self, identifier, name):
            resp = self.client.post("/api/v2/resource-servers", data={
                "identifier": identifier,
                "name": name,
            })
            if resp.status_code != 201:
                raise Exception(
                    "Error creating api '{}'. Received status {} and response {}".format(name, resp.status_code,
                                                                                         resp.json()))

        @_ratelimit_me
        def update(
                self,
                id,
                name,
                signing_alg,
                skip_consent_for_verifiable_first_party_clients,
                allow_offline_access,
                token_lifetime,
                token_lifetime_for_web,
                scopes
        ):
            resp = self.client.patch("/api/v2/resource-servers/{id}".format(id=id), {
                "name": name,
                "signing_alg": signing_alg,
                "skip_consent_for_verifiable_first_party_clients": skip_consent_for_verifiable_first_party_clients,
                "allow_offline_access": allow_offline_access,
                "token_lifetime": token_lifetime,
                "token_lifetime_for_web": token_lifetime_for_web,
                "scopes": scopes,
            })
            if resp.status_code != 200:
                raise Exception("Error updating resource server '{}'. Received status {} and response {}".format(
                    name, resp.status_code, resp.json()))

        @_ratelimit_me
        def get_all(self):
            resp = self.client.get("/api/v2/resource-servers")
            if resp.status_code != 200:
                raise Exception(
                    "Error getting registered apis. Received status {} and response {}".format(resp.status_code,
                                                                                               resp.json()))
            return resp.json()

        @_ratelimit_me
        def delete(self, id):
            resp = self.client.delete("/api/v2/resource-servers/{id}".format(id=id))
            if resp.status_code != 204:
                raise Exception(
                    "Error deleting resource server. Received status {} and reponse {}".format(resp.status_code,
                                                                                               resp.json()))

    class Clients(RateLimiter):
        def __init__(self, client):
            self.client = client

        @_ratelimit_me
        def get_all(self, fields=None):
            params = {}
            if fields:
                params["fields"] = ",".join(fields)

            resp = self.client.get("/api/v2/clients", params=params)
            if resp.status_code != 200:
                raise Exception(
                    "Error fetching clients. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        @_ratelimit_me
        def delete(self, client_id):
            resp = self.client.delete("/api/v2/clients/{id}".format(id=client_id))
            if resp.status_code != 204:
                raise Exception(
                    "Error deleting client. Received status {} and response {}".format(resp.status_code, resp.json()))

        @_ratelimit_me
        def create(self, name):
            resp = self.client.post("/api/v2/clients", data={"name": name})
            if resp.status_code != 201:
                raise Exception(
                    "Error creating client '{}'. Received status {} and response {}".format(name, resp.status_code,
                                                                                            resp.json()))

        @_ratelimit_me
        def update(
                self,
                client_id,
                jwt_lifetime_seconds,
                jwt_algorithm,
                description,
                app_type,
                token_endpoint_auth_method,
                callbacks,
                allowed_logout_urls,
                allowed_cors_origins,
                grant_types,
                allowed_web_origins,
                addons
        ):
            resp = self.client.patch("/api/v2/clients/{id}".format(id=client_id), {
                "jwt_configuration": {
                    "lifetime_in_seconds": jwt_lifetime_seconds,
                    "alg": jwt_algorithm
                },
                "description": description,
                "app_type": app_type,
                "token_endpoint_auth_method": token_endpoint_auth_method,
                "callbacks": callbacks,
                "allowed_logout_urls": allowed_logout_urls,
                "allowed_origins": allowed_cors_origins,
                "grant_types": grant_types,
                "web_origins": allowed_web_origins,
                "addons": addons
            })
            if resp.status_code != 200:
                raise Exception("Error updating client '{}'. Received status {} and response {}".format(
                    client_id, resp.status_code, resp.json()))

    class ClientGrants(RateLimiter):
        def __init__(self, client):
            self.client = client

        @_ratelimit_me
        def get_all(self):
            resp = self.client.get("/api/v2/client-grants")
            if resp.status_code != 200:
                raise Exception(
                    "Error fetching client grants. Received status {} and response {}".format(resp.status_code,
                                                                                              resp.json()))
            return resp.json()

        @_ratelimit_me
        def create(self, client_id, grant_api, scope):
            resp = self.client.post("/api/v2/client-grants", data={
                "client_id": client_id,
                "audience": grant_api,
                "scope": scope
            })
            if resp.status_code != 201:
                raise Exception(
                    "Error creating client_grant for '{}'. Received status {} and response {}".format(client_id,
                                                                                                      resp.status_code,
                                                                                                      resp.text))

        @_ratelimit_me
        def delete(self, client_grant_id):
            resp = self.client.delete("/api/v2/client-grants/{id}".format(id=client_grant_id))
            if resp.status_code != 204:
                raise Exception(
                    "Error deleting client grant. Received status {} and response {}".format(resp.status_code,
                                                                                             resp.text1))

    class Rules(RateLimiter):
        def __init__(self, client):
            self.client = client

        def __url(self, id=None):
            if id:
                return "/api/v2/rules/{id}".format(id=id)
            return "/api/v2/rules"

        @_ratelimit_me
        def get_all(self):
            resp = self.client.get(self.__url())
            if resp.status_code != 200:
                raise Exception(
                    "Error getting registered rules. Received status {} and response {}".format(resp.status_code,
                                                                                                resp.json()))
            return resp.json()

        @_ratelimit_me
        def delete(self, rule_id):
            resp = self.client.delete(self.__url(rule_id))
            if resp.status_code != 204:
                raise Exception("Error deleting rule with id {}. Received status {} and response {}".format(rule_id,
                                                                                                            resp.status_code,
                                                                                                            resp.json()))

        @_ratelimit_me
        def create(self, name, script, order, enabled=True):
            resp = self.client.post(self.__url(), {
                "name": name,
                "script": script,
                "order": order,
                "enabled": enabled
            })
            if resp.status_code != 201:
                raise Exception(
                    "Error creating rule '{}'. Received status {} and response {}".format(name, resp.status_code,
                                                                                          resp.json()))

    class Actions(RateLimiter):
        def __init__(self, client):
            self.client = client

        def __url(self, id=None):
            if id:
                return "/api/v2/actions/actions/{id}".format(id=id)
            return "/api/v2/actions/actions"

        @_ratelimit_me
        def get_actions(self):
            resp = self.client.get(self.__url())
            if resp.status_code // 100 != 2:
                raise Exception(
                    "Error getting registered actions. Received status {} and response {}".format(resp.status_code,
                                                                                                resp.json()))
            return resp.json()

        @_ratelimit_me
        def delete(self, action_id):
            resp = self.client.delete(self.__url(action_id))
            if resp.status_code // 100 != 2:
                raise Exception("Error deleting action with id {}. Received status {} and response {}".format(action_id,
                                                                                                            resp.status_code,
                                                                                                            resp.json()))

        @_ratelimit_me
        def create(self, action):
            resp = self.client.post(self.__url(), {
                "name": action.name,
                "supported_triggers": action.supported_triggers,
                "code": action.script,
                "dependencies": action.dependencies,
                "runtime": action.runtime,
                "secrets": action.secrets
            })
            if resp.status_code // 100 != 2:
                raise Exception(
                    "Error creating action '{}'. Received status {} and response {}".format(action.name, resp.status_code,
                                                                                          resp.json()))
            return resp.json()

        @_ratelimit_me
        def update(self, action_id, action):
            resp = self.client.patch(self.__url(action_id), {
                "name": action.name,
                "code": action.script,
                "dependencies": action.dependencies,
                "runtime": action.runtime,
                "secrets": action.secrets
            })
            if resp.status_code // 100 != 2:
                raise Exception(
                    "Error updating action with id {}. Received status {} and response {}".format(action_id, resp.status_code,
                                                                                            resp.json()))
            return resp.json()

        @_ratelimit_me
        def deploy(self, action_id):
            resp = self.client.post(self.__url(os.path.join(action_id, 'deploy')))
            if resp.status_code // 100 != 2:
                raise Exception("Error deploying action with id {}. Received status {} and response {}".format(action_id,
                                                                                                              resp.status_code,
                                                                                                              resp.json()))

        @_ratelimit_me
        def update_trigger_bindings(self, trigger_id, bindings):
            resp = self.client.patch("/api/v2/actions/triggers/{}/bindings".format(trigger_id), {
                "bindings": bindings
            })
            if resp.status_code // 100 != 2:
                raise Exception("Error updating binding. Received status {} and response {}".format(resp.status_code, resp.json()))

            return resp.json()

        @_ratelimit_me
        def get_trigger_bindings(self, trigger_id):
            resp = self.client.get("/api/v2/actions/triggers/{}/bindings".format(trigger_id))
            if resp.status_code // 100 != 2:
                raise Exception("Error retrieving bindings. Received status {} and response {}".format(resp.status_code, resp.json()))

    def __init__(self, management_audience, base_url, env):
        secrets = self.read_secrets(env)
        ApiClientWithAuth.__init__(self, base_url, secrets["management_client_id"], secrets["management_client_secret"],
                                   management_audience, base_url)

        ONE_SECOND = 1
        rate_limit_for_env = {
            "prod": 15,
            "staging": 2,
            "test": 2,
        }
        ratelimit = rate_limit_for_env.get(env) or rate_limit_for_env["test"]
        ratelimiter = limits(ratelimit, period=ONE_SECOND)

        self.resource_server = self.ResourceServer.with_rate_limiter(self, ratelimiter)
        self.clients = self.Clients.with_rate_limiter(self, ratelimiter)
        self.client_grants = self.ClientGrants.with_rate_limiter(self, ratelimiter)
        self.rules = self.Rules.with_rate_limiter(self, ratelimiter)
        self.actions = self.Actions.with_rate_limiter(self, ratelimiter)

    def read_secrets(self, env):
        filepath = "scripts/pyshare/auth0/auth0_management_secrets.json"
        with cd(settings.ndla_deploy_path):
            try:
                content = subprocess.check_output("blackbox_cat {}".format(filepath), shell=True,
                                                  stderr=open(os.devnull, 'w'), close_fds=True)
            except subprocess.CalledProcessError as e:
                error_message(
                    "Got error when trying to access blackbox. You have it installed? (see the Secrets section of ReadMe.md for details)")
                raise e

        return json.loads(content)[env]
