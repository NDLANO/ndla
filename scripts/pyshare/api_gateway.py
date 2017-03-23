import requests
import sys
import time
import yaml
import argparse
from termcolor import cprint

import ndla_settings as settings
from ndla_utils import milestone_message, warning_message, error_message, env_folders, autocomplete, state_path
from ssh_utils import NDLASSHTunnel
from terraform_output import TerraformOutput

class ComponentRouting(object):
    component_name = None
    request_path = None
    strip_request_path = False
    key_auth = None
    enabled = False
    upstream_url = None

    def __init__(self, component_name, request_path, strip_request_path, key_auth, upstream_url, enabled, add_key_auth):
        self.component_name = component_name
        self.request_path = request_path
        self.strip_request_path = strip_request_path
        self.key_auth = key_auth
        self.upstream_url = upstream_url
        self.enabled = enabled
        self.add_key_auth = add_key_auth

    def enabled_for_environment(self, env_name):
        if env_name == settings.production_environment:
            return self.enabled
        return True


class ApiGateway(object):
    env_name = None
    tunnel = None
    endpoints = None
    components = None
    kill_list = None

    def __init__(self, env_name, tunnel, endpoints={}):
        self.env_name = env_name
        self.tunnel = tunnel
        self.endpoints = endpoints
        self.components = {}

    def setup_routing(self):
        self.wait_for_api_gateway_to_become_available()
        self.read_component_list()
        self.kill_list = [x["name"] for x in requests.get(self.api_gateway_url("/apis")).json()["data"]]

        if self.env_name == settings.local_environment:
            self.endpoints = self.endpoints_from_components()

        for component_key in self.components_in_environment():
            self.remove_from_kill_list(component_key)

        for component_key in self.kill_list:
            warning_message("Removing routing for component {}.".format(component_key))
            self.delete_component(component_key)

        for component_key in self.components_in_environment():
            if not self.component_registered_correctly(component_key):
                milestone_message("Recreating routing for component {} due to either missing or incorrect configuration.".format(component_key))
                self.delete_component(component_key)
                self.create_component(component_key)

    def read_component_list(self):
        with open(settings.kong_config_file, 'r') as stream:
            yml = yaml.load(stream)
            if yml:
                for component_name in yml.keys():
                    item = dict(yml[component_name])
                    component_key = item.get("name", component_name)

                    upstream_url = None
                    if "upstream-url" in item.keys():
                        upstream_url = item["upstream-url"].get(self.env_name)

                    self.components[component_key] = ComponentRouting(
                        component_name,
                        item.get("request-path"),
                        item.get("strip-request-path", False),
                        item.get("key-auth"),
                        upstream_url,
                        item.get("prod-enabled"),
                        item.get("add_key_auth", True))

    def endpoints_from_components(self):
        return {comp.component_name: "http://{}.ndla-local".format(comp.component_name) for comp in self.components.values() if comp.upstream_url is None}

    def wait_for_api_gateway_to_become_available(self):
        sleep_between_tries = 2
        number_of_tries = 150
        attempt = 1

        def wait_and_show_progress():
            sys.stdout.write(".")
            sys.stdout.flush()
            time.sleep(sleep_between_tries)
            return 1

        sys.stdout.write("Waiting (max {} seconds) for api-gateway to become available ".format(sleep_between_tries * number_of_tries))
        sys.stdout.flush()
        while attempt <= number_of_tries:
            try:
                if requests.get(self.api_gateway_url("/status")).status_code == 200:
                    print ""
                    return
                else:
                    attempt += wait_and_show_progress()
            except requests.exceptions.ConnectionError:
                attempt += wait_and_show_progress()

        warning_message("Not able to contact api-gateway after {} seconds. Aborting".format(sleep_between_tries * number_of_tries))

    def component_registered_correctly(self, component_key):
        response = requests.get(self.api_gateway_url("/apis/{}".format(component_key)))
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
                if desired_data.key_auth:
                    plugin_response = requests.get(self.api_gateway_url("/apis/{}/plugins?name=key-auth".format(component_key)))
                    plugins = plugin_response.json()["data"]
                    if len(plugins) == 0:
                        return False

                    key_names = plugins[0]["config"]["key_names"]
                    registered_key_names = ",".join(sorted(key_names))
                    desired_key_names = ",".join(sorted(desired_data.key_auth.split(",")))

                    if registered_key_names != desired_key_names:
                        return False

        return True

    def create_component(self, component_key):
        routing_details = self.components[component_key]
        endpoint = self.endpoint(component_key)
        if endpoint:
            create_response = requests.post(
                self.api_gateway_url("/apis"),
                data={
                    "name": component_key,
                    "upstream_url": endpoint,
                    "request_path": routing_details.request_path,
                    "strip_request_path": routing_details.strip_request_path,
                    "preserve_host": True})

            if not create_response.status_code == 201:
                raise Exception("Error creating component {}. Received status {} and response {}".format(
                    component_key, create_response.status_code, create_response.json()))

            if routing_details.add_key_auth:
                auth_response = requests.post(
                    self.api_gateway_url("/apis/{}/plugins/".format(component_key)),
                    data={"name": "key-auth", "config.key_names": "apikey,app-key"})

                if not auth_response.status_code == 201:
                    raise Exception("Error adding key-auth to {}. Received status {} and response {}".format(
                        component_key, auth_response.status_code, auth_response.json()))

    def endpoint(self, component_key):
        if component_key in self.components:
            component_data = self.components[component_key]
            return self.endpoints.get(component_data.component_name) or component_data.upstream_url
        else:
            return None

    def delete_component(self, component_key):
        requests.delete(self.api_gateway_url("/apis/{}".format(component_key)))

    def remove_from_kill_list(self, component):
        if component in self.kill_list:
            self.kill_list.remove(component)

    def api_gateway_url(self, context_path):
        return "http://{}:{}{}".format(self.tunnel.local_bind_address, self.tunnel.local_bind_port, context_path)

    def components_in_environment(self):
        for_environment = {k: v for k, v in self.components.iteritems() if v.enabled_for_environment(self.env_name)}.keys()
        return [x for x in for_environment if self.endpoint(x)]

    def generate_consumer_and_api_key(self, consumer_custom_id, api_key=None):
        create_consumer_response = requests.post(self.api_gateway_url("/consumers"),
                                                 data={"custom_id": consumer_custom_id})

        if not create_consumer_response.status_code == 201:
            raise Exception("Error creating consumer {}. Received status {} and response {}".format(
                consumer_custom_id, create_consumer_response.status_code, create_consumer_response.json()))

        consumer_id = create_consumer_response.json()["id"]
        generate_api_key_response = requests.post(self.api_gateway_url("/consumers/{}/key-auth".format(consumer_id)),
                                                  data={"key": api_key})

        if not generate_api_key_response.status_code == 201:
            raise Exception("Error creating api key {}. Received status {} and response {}".format(
                api_key, generate_api_key_response.status_code, generate_api_key_response.text))

        return generate_api_key_response.json()["key"]


def routing(args):
    class Mocktunnel:
        def __init__(self):
            self.local_bind_address = "localhost"
            self.local_bind_port = 8001

    env_name = args.env
    milestone_message("Setting up routing for environment {}".format(env_name))

    if env_name == settings.local_environment:
        ApiGateway(args.env, Mocktunnel()).setup_routing()
    else:
        endpoints = TerraformOutput(state_path(env_name)).endpoints()
        try:
            with NDLASSHTunnel(env_name, "api-gateway", "localhost", 8001) as tunnel:
                ApiGateway(env_name, tunnel, endpoints).setup_routing()
        except:
            error_message('Could not set up api-gateway correctly. This means the env will not work properly. Aborting...')
            raise


def main(main_args):
    available_commands = {'routing': routing}
    available_envs = env_folders()

    def parse_args(args):
        prog = "ndla auth"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script performing api-gateway related tasks",
            epilog="""Examples:
        $ {prog} routing <env> # Setup routing in the environment <env>.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('command', help='|'.join(available_commands.keys()))
        parser.add_argument('env', help='environment')
        return parser.parse_args(args)

    if '--complete' in main_args:
        available_values = {1: available_commands.keys(), 2: available_envs}
        print ' '.join(autocomplete(main_args[1:], available_values))
        return

    args = parse_args(main_args[1:])
    chosen_command = available_commands[args.command]
    chosen_command(args)


if __name__ == '__main__':
    main(sys.argv[1:])
