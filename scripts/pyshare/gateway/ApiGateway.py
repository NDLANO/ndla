import requests
import sys
import time
import yaml
from ..import ndla_settings as settings
from ..ndla_utils import warning_message, run_local, run_remote
from ..ssh_utils import NDLASSHTunnel
from ..s3 import S3

class ApiGateway(object):
    env_name = None
    tunnel = None

    def __init__(self, env_name, tunnel):
        self.env_name = env_name
        self.tunnel = tunnel

    def get(self, path, query_params=None):
        return requests.get(self.api_gateway_url(path), query_params)

    def delete(self, path):
        return requests.delete(self.api_gateway_url(path))

    def post(self, path, data):
        return requests.post(self.api_gateway_url(path), json=data)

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
                if requests.get(self.api_gateway_url("/status"), timeout=1).status_code == 200:
                    print ""
                    return
                else:
                    attempt += wait_and_show_progress()
            except requests.exceptions.Timeout:
                attempt += wait_and_show_progress()
            except requests.exceptions.ConnectionError:
                attempt += wait_and_show_progress()

        warning_message("Not able to contact api-gateway after {} seconds. Aborting".format(sleep_between_tries * number_of_tries))

    def api_gateway_url(self, context_path):
        return "http://{}:{}{}".format(self.tunnel.local_bind_address, self.tunnel.local_bind_port, context_path)

    def migrate(self, environment, force):
        with open(settings.kong_config_file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["kong"]:
                version = unicode(yml["kong"].get("version"))

        deployed = 0 if force else self.get("/").json()["version"]
        print deployed, version
        print type(deployed), type(version)
        print deployed < version

        if deployed < version:
            print "Migrating kong version from {} to {}".format(deployed, version)
            self._run_kong_migrations(environment, version)
        else:
            print "Kong version not changed."

    def _run_kong_migrations(self, environment, version):
        secrets = self._get_secrets(environment)
        local_param = ''
        if environment == "local":
            local_param = "--link postgres:postgres --net local_ndla-network"

        command = ("docker run --rm {}".format(local_param) +
            " -e \"KONG_DATABASE=postgres\"" +
            " -e \"KONG_PG_HOST={}\"".format(secrets["META_SERVER"]) +
            " -e \"KONG_PG_PORT={}\"".format(secrets["META_PORT"])+
            " -e \"KONG_PG_DATABASE={}\"".format(secrets["META_RESOURCE"])+
            " -e \"KONG_PG_SCHEMA={}\"".format(secrets["META_SCHEMA"])+
            " -e \"KONG_PG_USER={}\"".format(secrets["META_USER_NAME"])+
            " -e \"KONG_PG_PASSWORD={}\"".format(secrets["META_PASSWORD"])+
            " kong:{} kong migrations up -v".format(version))

        if environment == "local":
            run_local(command, None)
        else:
            with NDLASSHTunnel(environment, "api-gateway", "localhost", 22) as ssh_tunnel:
                run_remote(command, "ndla@localhost:{}".format(ssh_tunnel.local_bind_port))

    def _get_secrets(self, environment):
        if environment == "local":
            with open(settings.local_docker_config_file, 'r') as stream:
                yml = yaml.load(stream)
                variables = yml["services"]["api-gateway"]["environment"]
                secrets = {
                    "META_SERVER": self._get_variable(variables,"KONG_PG_HOST"),
                    "META_RESOURCE": self._get_variable(variables,"KONG_PG_DATABASE"),
                    "META_SCHEMA": self._get_variable(variables,"KONG_PG_SCHEMA"),
                    "META_PORT": self._get_variable(variables,"KONG_PG_PORT"),
                    "META_USER_NAME": self._get_variable(variables,"KONG_PG_USER"),
                    "META_PASSWORD": self._get_variable(variables,"KONG_PG_PASSWORD")
                }
        else:
            secrets =  S3("{}.secrets.ndla".format(environment), environment).download_as_json("api-gateway.secrets")
        return secrets

    def _get_variable(self, list, name):
        for variable in list:
            if variable.startswith(name):
                return variable[len(name)+1:len(variable)]
