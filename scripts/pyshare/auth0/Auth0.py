import json
import math
import os
import subprocess
from ratelimit import limits, sleep_and_retry

from .. import ndla_settings as settings
from ..ApiClientWithAuth import ApiClientWithAuth
from ..ndla_utils import cd, error_message, warning_message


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
                scopes,
                enforce_policies,
                token_dialect
        ):
            resp = self.client.patch("/api/v2/resource-servers/{id}".format(id=id), {
                "name": name,
                "signing_alg": signing_alg,
                "skip_consent_for_verifiable_first_party_clients": skip_consent_for_verifiable_first_party_clients,
                "allow_offline_access": allow_offline_access,
                "token_lifetime": token_lifetime,
                "token_lifetime_for_web": token_lifetime_for_web,
                "scopes": scopes,
                "enforce_policies": enforce_policies,
                "token_dialect": token_dialect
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
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error getting registered actions. Received status {} and response {}".format(resp.status_code,
                                                                                                resp.json()))
            return resp.json()

        @_ratelimit_me
        def delete(self, action_id):
            resp = self.client.delete(self.__url(action_id))
            if resp.status_code not in range(200, 300):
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
            if resp.status_code not in range(200, 300):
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
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error updating action with id {}. Received status {} and response {}".format(action_id, resp.status_code,
                                                                                            resp.json()))
            return resp.json()

        @_ratelimit_me
        def deploy(self, action_id):
            resp = self.client.post(self.__url(os.path.join(action_id, 'deploy')))
            if resp.status_code not in range(200, 300):
                raise Exception("Error deploying action with id {}. Received status {} and response {}".format(action_id,
                                                                                                              resp.status_code,
                                                                                                              resp.json()))

        @_ratelimit_me
        def update_trigger_bindings(self, trigger_id, bindings):
            resp = self.client.patch("/api/v2/actions/triggers/{}/bindings".format(trigger_id), {
                "bindings": bindings
            })
            if resp.status_code == 404:
                warning_message(f"Trigger id: '{trigger_id}' was not found, this is probably because this is the first time you are running the script, otherwise investigate :^)")
                return None
            if resp.status_code not in range(200, 300):
                raise Exception("Error updating binding. Received status {} and response {}".format(resp.status_code, resp.json()))

            return resp.json()

        @_ratelimit_me
        def get_triggers(self):
            resp = self.client.get("/api/v2/actions/triggers")
            if resp.status_code not in range(200, 300):
                raise Exception("Error retrieving bindings. Received status {} and response {}".format(resp.status_code, resp.json()))

            return resp.json()

    class Roles(RateLimiter):
        def __init__(self, client):
            self.client = client

        def __url(self, id=None):
            if id:
                return "/api/v2/roles/{id}".format(id=id)
            return "/api/v2/roles"

        @_ratelimit_me
        def get_roles(self):
            resp = self.client.get(self.__url())
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error getting roles. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        @_ratelimit_me
        def create(self, role):
            resp = self.client.post(self.__url(), {
                "name": role.name,
                "description": role.description,
            })
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error creating role '{}'. Received status {} and response {}".format(role.name, resp.status_code,
                                                                                          resp.json()))
            return resp.json()

        @_ratelimit_me
        def update(self, role_id, role):
            resp = self.client.patch(self.__url(role_id), {
                "name": role.name,
                "description": role.description,
            })
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error updating role with id {}. Received status {} and response {}".format(role_id, resp.status_code,
                                                                                                resp.json()))
            return resp.json()

        @_ratelimit_me
        def delete(self, role_id):
            resp = self.client.delete(self.__url(role_id))
            if resp.status_code not in range(200, 300):
                raise Exception("Error deleting role with id {}. Received status {} and response {}".format(role_id,
                                                                                                            resp.status_code,
                                                                                                            resp.json()))

        @_ratelimit_me
        def get_permissions_from_role(self, role_id):
            resp = self.client.get(self.__url(os.path.join(role_id, 'permissions')))
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error getting permissions with role id {}. Received status {} and response {}".format(role_id, resp.status_code,
                                                                                                             resp.json()))
            return resp.json()

        @_ratelimit_me
        def add_permissions_to_role(self, role_id, permissions):
            resp = self.client.post(self.__url(os.path.join(role_id, 'permissions')), {"permissions": permissions})
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error adding permissions to role with id {}. Received status {} and response {}".format(role_id, resp.status_code,
                                                                                                resp.json()))

        @_ratelimit_me
        def remove_permissions_from_role(self, role_id, permissions):
            resp = self.client.delete(self.__url(os.path.join(role_id, 'permissions')), {"permissions": permissions})
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error adding permissions to role with id {}. Received status {} and response {}".format(role_id, resp.status_code,
                                                                                                             resp.json()))

        @_ratelimit_me
        def assign_users_to_role(self, role_id, users):
            resp = self.client.post(self.__url(os.path.join(role_id, 'users')), {"users": users})
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error assigning users to role with id {}. Received status {} and response {}".format(role_id, resp.status_code,
                                                                                                          resp.json()))

        @_ratelimit_me
        def get_user_page(self, url, include_totals=False, page=0, page_size=50):
            params = {"include_totals": str(include_totals).lower(), "page": page, "per_page": page_size}
            resp = self.client.get(url, params=params)
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error getting page of users. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        @_ratelimit_me
        def get_users_associated_with_a_role(self, role_id):
            url = self.__url(os.path.join(role_id, 'users'))
            response = self.get_user_page(url, True, 0, 50)
            result = response['users']
            pages = math.ceil(response['total'] / 50)
            for i in range(1, pages):
                result += self.get_user_page(url, False, i, 50)
            return result

    class Users(RateLimiter):
        def __init__(self, client):
            self.client = client

        def __url(self, id=None):
            if id:
                return "/api/v2/users/{id}".format(id=id)
            return "/api/v2/users"

        @_ratelimit_me
        def search_users(self, query, include_totals=False, page=0, page_size=50):
            search_params = {"q": query, "search_engine": "v3", "include_totals": str(include_totals).lower() , "page": page, "per_page": page_size}
            resp = self.client.get(self.__url(), params=search_params)
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error getting users. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        @_ratelimit_me
        def get_user_by_email(self, search_params):
            search_params_dict = {
                "fields": search_params.get("fields"),
                "include_fields": search_params.get("include_fields"),
                "email": search_params.get("email")
            }
            resp = self.client.get("/api/v2/users-by-email", params=search_params_dict)
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error getting users. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        @_ratelimit_me
        def update(self, user_id, user_data):
            resp = self.client.patch(self.__url(user_id), {
                "app_metadata": user_data['app_metadata']
            })
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error getting users. Received status {} and response {}".format(resp.status_code, resp.json()))
            return resp.json()

        @_ratelimit_me
        def remove_roles_from_user(self, user_id, roles):
            resp = self.client.delete(self.__url(os.path.join(user_id, 'roles')), {"roles": roles})
            if resp.status_code not in range(200, 300):
                raise Exception(
                    "Error removing roles from user. Received status {} and response {}".format(resp.status_code, resp.json()))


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
        self.roles = self.Roles.with_rate_limiter(self, ratelimiter)
        self.users = self.Users.with_rate_limiter(self, ratelimiter)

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
