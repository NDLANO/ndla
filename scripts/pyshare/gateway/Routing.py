import yaml

from .. import ndla_settings as settings
from ..ndla_utils import milestone_message, warning_message, print_json


class ComponentRouting(object):
    api_name = None
    component_name = None
    uris = None
    strip_uri = False
    preserve_host = True
    key_auth = None
    enabled = False
    upstream_url = None
    add_jwt = None
    allow_cors = None
    add_correlation_id = None
    response_caching = None

    def __init__(self, api_name, component_name, uris, strip_uri, upstream_url, enabled, add_jwt, allow_cors, add_correlation_id, preserve_host, response_caching):
        self.api_name = api_name
        self.component_name = component_name
        self.uris = uris
        self.strip_uri = strip_uri
        self.preserve_host = preserve_host
        self.upstream_url = upstream_url
        self.enabled = enabled
        self.add_jwt = add_jwt
        self.allow_cors = allow_cors
        self.add_correlation_id = add_correlation_id
        self.response_caching = response_caching

    def enabled_for_environment(self, env_name):
        if env_name == settings.production_environment:
            return self.enabled
        return True

    def __repr__(self):
        return str(self.__dict__)

class Routing(object):
    api_cache_url = "http://localhost:8080"
    env_name = None
    api_gateway = None
    endpoints = None
    components = {}
    kill_list = None
    force_recreate = None
    verbose = False

    def __init__(self, env_name, api_gateway, force_recreate, verbose = False, endpoints=None):
        self.endpoints = endpoints
        self.env_name = env_name
        self.api_gateway = api_gateway
        self.endpoints = endpoints
        self.components = {}
        self.hosts = settings.ndla_allowed_hosts
        self.force_recreate = force_recreate
        self.verbose = verbose


    def print_routing(self, verbose):
        self.api_gateway.wait_for_api_gateway_to_become_available()
        response = self.api_gateway.get("/apis").json()
        print "Apis:"
        print_json(response, verbose)


    def setup_routing(self):
        self.api_gateway.wait_for_api_gateway_to_become_available()
        self.read_component_list()
        self.kill_list = [x["name"] for x in self.api_gateway.get("/apis").json()["data"]]

        if self.env_name == settings.local_environment:
            self.endpoints = self.endpoints_from_components()
            self.hosts = settings.local_allowed_hosts

        for component_key in self.components_in_environment():
            if component_key in self.kill_list:
                self.kill_list.remove(component_key)

        for component_key in self.kill_list:
            warning_message("Removing routing for component {}.".format(component_key))
            self.delete_component(component_key)

        for component_key in self.components_in_environment():
            if not self.component_registered_correctly(component_key) or self.force_recreate:
                milestone_message("Recreating routing for component {} due to either missing or incorrect configuration.".format(component_key))
                self.delete_component(component_key)
                self.create_component(component_key)

    def endpoints_from_components(self):
        return {comp.component_name: "http://{}.ndla-local".format(comp.component_name) for comp in self.components.values() if comp.upstream_url is None}

    def read_component_list(self):
        with open(settings.kong_config_file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["routes"]:
                routes = dict(yml["routes"])
                for component_name in routes.keys():
                    item = routes[component_name]
                    prod_enabled = item.get("prod-enabled")
                    cors_allowed = item.get("allow-cors", True)
                    correlation_id_enabled = item.get("correlation-id", True)


                    if "secured" in item.keys():
                        response_caching = item["secured"].get("response-caching", False)
                        secure_api = "{}-secured".format(component_name)
                        secured_uris = item["secured"]["uris"]
                        strip_uri = item["secured"].get("strip-uri", False)
                        preserve_host = item["secured"].get("preserve-host", True)
                        upstream_url = None
                        if "upstream-url" in item["secured"].keys():
                            upstream_url = item["secured"]["upstream-url"].get(self.env_name)

                        self.components[secure_api] = ComponentRouting(secure_api, component_name, secured_uris, strip_uri, upstream_url, prod_enabled, True, cors_allowed, correlation_id_enabled, preserve_host, response_caching)

                    if "open" in item.keys():
                        response_caching = item["open"].get("response-caching", False)
                        open_api = "{}-open".format(component_name)
                        open_uris = item["open"]["uris"]
                        strip_uri = item["open"].get("strip-uri", False)
                        preserve_host = item["open"].get("preserve-host", True)
                        upstream_url = None
                        if "upstream-url" in item["open"].keys():
                            upstream_url = item["open"]["upstream-url"].get(self.env_name)

                        self.components[open_api] = ComponentRouting(open_api, component_name, open_uris, strip_uri, upstream_url, prod_enabled, False, cors_allowed, correlation_id_enabled, preserve_host, response_caching)

    def __print_discrepancy(self, value, specified, registered):
        print("{} misconfigured.\nRegistered value: \n{}\nSpecified value: \n{}".format(value, registered, specified))

    def component_registered_correctly(self, component_key):
        response = self.api_gateway.get("/apis/{}".format(component_key))
        if response.status_code != 200:
            if self.verbose:
                print("Got wrong status for api with name {}. Expected value: 200. Got value: {}", component_key, response.status_code)
            return False
        else:
            desired_data = self.components[component_key]
            registered_data = response.json()
            uris_matches = registered_data["uris"] == desired_data.uris
            upstream_url_matches = registered_data["upstream_url"] == self.endpoint(component_key)
            strip_uri_matches = registered_data["strip_uri"] == desired_data.strip_uri
            hosts_matches = registered_data["hosts"] == self.hosts
            preserve_host_matches = registered_data["preserve_host"] == desired_data.preserve_host
            if not (uris_matches and upstream_url_matches and strip_uri_matches and hosts_matches and preserve_host_matches):
                if self.verbose:
                    if not uris_matches:
                        self.__print_discrepancy("Uri's for api with name {}".format(component_key), desired_data.uris, registered_data["uris"])
                    if not upstream_url_matches:
                        self.__print_discrepancy("Upstream url for api with name {}".format(component_key), self.endpoint(component_key), registered_data["upstream_url"])
                    if not strip_uri_matches:
                        self.__print_discrepancy("Upstream url for api with name {}".format(component_key), desired_data.strip_uri, registered_data["strip_uri"])
                    if not hosts_matches:
                        self.__print_discrepancy("Upstream url for api with name {}".format(component_key), self.hosts, registered_data["hosts"])
                    if not preserve_host_matches:
                        self.__print_discrepancy("Upstream url for api with name {}".format(component_key), desired_data.preserve_host, registered_data["preserve_host"])
                return False
            else:
                plugin_response = self.api_gateway.get("/apis/{}/plugins?name=jwt".format(component_key))
                plugins = plugin_response.json()["data"]
                if desired_data.add_jwt:
                    if len(plugins) == 0:
                        if self.verbose:
                            self.__print_discrepancy("JWT plugin for api with name {}".format(component_key), "True", "False")
                        return False
                else:
                    if len(plugins) > 0:
                        if self.verbose:
                            self.__print_discrepancy("JWT plugin for api with name {}".format(component_key), "False", "True")
                        return False

                cors_response = self.api_gateway.get("/apis/{}/plugins?name=cors".format(component_key))
                cors_plugins = cors_response.json()["data"]
                if desired_data.allow_cors:
                    if len(cors_plugins) == 0:
                        if self.verbose:
                            self.__print_discrepancy("CORS enabled for api with name {}".format(component_key), "True", "False")
                        return False
                else:
                    if len(cors_plugins) > 0:
                        if self.verbose:
                            self.__print_discrepancy("CORS enabled for api with name {}".format(component_key), "False", "True")
                        return False

                correlation_id_response = self.api_gateway.get("/apis/{}/plugins?name=correlation-id".format(component_key))
                correlation_id_plugins = correlation_id_response.json()["data"]
                if desired_data.add_correlation_id:
                    if len(correlation_id_plugins) == 0:
                        if self.verbose:
                            self.__print_discrepancy("CorrelationID enabled for api with name {}".format(component_key), "True", "False")
                        return False
                else:
                    if len(correlation_id_plugins) > 0:
                        if self.verbose:
                            self.__print_discrepancy("CorrelationID enabled for api with name {}".format(component_key), "False", "True")
                        return False

        return True

    def create_component(self, component_key):
        routing_details = self.components[component_key]
        endpoint = self.endpoint(component_key)
        if not endpoint:
            return

        create_response = self.api_gateway.post("/apis", {
            "name": component_key,
            "upstream_url": endpoint if not routing_details.response_caching else self.api_cache_url,
            "uris": routing_details.uris,
            "strip_uri": routing_details.strip_uri,
            "hosts": self.hosts,
            "preserve_host": routing_details.preserve_host})

        if not create_response.status_code == 201:
            raise Exception("Error creating component {}. Received status {} and response {}".format(
                component_key, create_response.status_code, create_response.json()))

        if routing_details.add_jwt:
            auth_response = self.api_gateway.post("/apis/{}/plugins/".format(component_key),
                                                  {"name": "jwt", "config.claims_to_verify": "exp", "config.key_claim_name": "https://ndla.no/client_id"})
            if not auth_response.status_code == 201:
                raise Exception("Error adding JWT to {}. Received status {} and response {}".format(
                    component_key, auth_response.status_code, auth_response.json()))

        if routing_details.allow_cors:
            cors_response = self.api_gateway.post("/apis/{}/plugins/".format(component_key), {
                "name": "cors",
                "config.origins": "*",
                "config.credentials": True,
                "config.headers": "DNT,X-CustomHeader,Keep-Alive,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Authorization",
                "config.exposed_headers": "*",
                "config.methods": "GET, POST, PUT, PATCH, DELETE, HEAD",
                "config.max_age": 1728000
            })
            if not cors_response.status_code == 201:
                raise Exception("Error adding CORS to {}. Received status {} and response {}".format(
                    component_key, cors_response.status_code, cors_response.json()))

        if routing_details.add_correlation_id:
            correlation_response = self.api_gateway.post("/apis/{}/plugins/".format(component_key), {
                "name": "correlation-id",
                "config.header_name": "X-Correlation-ID",
                "config.generator": "uuid"
            })

            if not correlation_response.status_code == 201:
                raise Exception("Error adding Correlation-ID to {}. Received status {} and response {}".format(
                    component_key, correlation_response.status_code, correlation_response.json()))

        if routing_details.response_caching:
            request_transformer_response = self.api_gateway.post("/apis/{}/plugins/".format(component_key), {
                "name": "request-transformer",
                "config.remove.headers": "upstream-url",
                "config.append.headers": "upstream-url:{endpoint}".format(endpoint=endpoint)
            })
            if not request_transformer_response.status_code == 201:
                raise Exception("Error adding request tranformer plugin to {}. Received status {} and response {}".format(
                    component_key, request_transformer_response.status_code, request_transformer_response.json()))

    def endpoint(self, component_key):
        if component_key in self.components:
            component_data = self.components[component_key]
            return self.endpoints.get(component_data.component_name) or component_data.upstream_url
        else:
            return None

    def delete_component(self, component_key):
        self.api_gateway.delete("/apis/{}".format(component_key))

    def components_in_environment(self):
        for_environment = {k: v for k, v in self.components.iteritems() if v.enabled_for_environment(self.env_name)}.keys()
        return [x for x in for_environment if self.endpoint(x)]