import yaml

from .. import ndla_settings as settings
from .. ndla_utils import milestone_message, warning_message


class ComponentRouting(object):
    component_name = None
    request_path = None
    strip_request_path = False
    key_auth = None
    enabled = False
    upstream_url = None
    add_jwt = None

    def __init__(self, component_name, request_path, strip_request_path, upstream_url, enabled, add_jwt):
        self.component_name = component_name
        self.request_path = request_path
        self.strip_request_path = strip_request_path
        self.upstream_url = upstream_url
        self.enabled = enabled
        self.add_jwt = add_jwt

    def enabled_for_environment(self, env_name):
        if env_name == settings.production_environment:
            return self.enabled
        return True


class Routing(object):
    env_name = None
    api_gateway = None
    endpoints = None
    components = {}
    kill_list = None

    def __init__(self, env_name, api_gateway, endpoints=None):
        self.endpoints = endpoints
        self.env_name = env_name
        self.api_gateway = api_gateway
        self.endpoints = endpoints
        self.components = {}

    def setup_routing(self):
        self.api_gateway.wait_for_api_gateway_to_become_available()
        self.read_component_list()
        self.kill_list = [x["name"] for x in self.api_gateway.get("/apis").json()["data"]]

        if self.env_name == settings.local_environment:
            self.endpoints = self.endpoints_from_components()

        for component_key in self.components_in_environment():
            if component_key in self.kill_list:
                self.kill_list.remove(component_key)

        for component_key in self.kill_list:
            warning_message("Removing routing for component {}.".format(component_key))
            self.delete_component(component_key)

        for component_key in self.components_in_environment():
            if not self.component_registered_correctly(component_key):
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
                    component_key = item.get("name", component_name)

                    upstream_url = None
                    if "upstream-url" in item.keys():
                        upstream_url = item["upstream-url"].get(self.env_name)

                    self.components[component_key] = ComponentRouting(
                        component_name,
                        item.get("request-path"),
                        item.get("strip-request-path", False),
                        upstream_url,
                        item.get("prod-enabled"),
                        item.get("add_jwt", True))

    def component_registered_correctly(self, component_key):
        response = self.api_gateway.get("/apis/{}".format(component_key))
        if response.status_code != 200:
            return False
        else:
            desired_data = self.components[component_key]
            registered_data = response.json()
            request_path_matches = registered_data["request_path"] == desired_data.request_path
            upstream_url_matches = registered_data["upstream_url"] == self.endpoint(component_key)
            strip_request_path_matches = registered_data["strip_request_path"] == desired_data.strip_request_path
            if not (request_path_matches and upstream_url_matches and strip_request_path_matches):
                return False
            else:
                plugin_response = self.api_gateway.get("/apis/{}/plugins?name=jwt".format(component_key))
                plugins = plugin_response.json()["data"]
                if desired_data.add_jwt:
                    if len(plugins) == 0:
                        return False
                else:
                    if len(plugins) > 0:
                        return False

        return True

    def create_component(self, component_key):
        routing_details = self.components[component_key]
        endpoint = self.endpoint(component_key)
        if endpoint:
            create_response = self.api_gateway.post("/apis", {
                    "name": component_key,
                    "upstream_url": endpoint,
                    "request_path": routing_details.request_path,
                    "strip_request_path": routing_details.strip_request_path,
                    "preserve_host": True})

            if not create_response.status_code == 201:
                raise Exception("Error creating component {}. Received status {} and response {}".format(
                    component_key, create_response.status_code, create_response.json()))

            if routing_details.add_jwt:
                auth_response = self.api_gateway.post("/apis/{}/plugins/".format(component_key), {"name": "jwt", "config.claims_to_verify": "exp"})

                if not auth_response.status_code == 201:
                    raise Exception("Error adding JWT to {}. Received status {} and response {}".format(
                        component_key, auth_response.status_code, auth_response.json()))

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