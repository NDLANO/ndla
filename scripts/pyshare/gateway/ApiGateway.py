import requests
import sys
import time
import yaml
import shlex
from .. import ndla_settings as settings
from ..ndla_utils import warning_message, run_local, run_remote, info_message
from ..ssh_utils import NDLASSHTunnel
from ..s3 import S3
from ..kubectl import Kubectl, Jobs, Logs, Pods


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

        sys.stdout.write("Waiting (max {} seconds) for api-gateway to become available ".format(
            sleep_between_tries * number_of_tries))
        sys.stdout.flush()
        while attempt <= number_of_tries:
            try:
                if requests.get(self.api_gateway_url("/status"), timeout=1).status_code == 200:
                    print("")
                    return
                else:
                    attempt += wait_and_show_progress()
            except requests.exceptions.Timeout:
                attempt += wait_and_show_progress()
            except requests.exceptions.ConnectionError:
                attempt += wait_and_show_progress()

        warning_message(
            "Not able to contact api-gateway after {} seconds. Aborting".format(sleep_between_tries * number_of_tries))

    def api_gateway_url(self, context_path):
        if settings.env_is_k8s_enabled(self.env_name):
            return "http://{}:{}{}".format(self.tunnel.local_bind_address, self.tunnel.local_bind_port, context_path)
        else:
            return "http://{}:{}{}".format(self.tunnel.local_bind_address, self.tunnel.local_bind_port, context_path)

    def _get_kong_cmd(self, init, finish):
        if init and finish:
            info_message("Both initialize and finish set, that doesn't make sense. Assuming init.")
            init = True
            finish = False
        if init:
            info_message("Initializing kong migrations...")
            return "kong migrations bootstrap -v"
        elif finish:
            info_message("Finishing up kong migrations...")
            return "kong migrations finish -v"
        else:
            info_message("Starting kong migrations...")
            return "kong migrations up -v"

    def __get_deployed_version_if_up(self):
        try:
            return self.get("/").json()["version"]
        except:
            return 0

    def migrate(self, environment, init, finish):
        def new_migrate(self, environment, init, finish):
            with open(settings.kong_config_file, 'r') as stream:
                yml = yaml.load(stream)
                version = 0
                if yml and yml["kong"]:
                    version = yml["kong"].get("version")

            deployed = self.__get_deployed_version_if_up()

            print("Migrating kong version from {} to {}".format(deployed, version))
            if self.env_name == "local":
                self._run_local_kong_migrations(environment, version, init, finish)
            else:
                self._run_remote_kong_migrations(environment, version, init, finish)

        def old_migrate(self, environment, init, finish):
            with open(settings.kong_config_file, 'r') as stream:
                yml = yaml.load(stream)
                version = 0
                if yml and yml["kong"]:
                    version = yml["kong"].get("version")

            deployed = self.__get_deployed_version_if_up()

            print("Migrating kong version from {} to {}".format(deployed, version))
            self.old__run_kong_migrations(environment, version, init, finish)

        if settings.env_is_k8s_enabled(environment):
            return new_migrate(self, environment, init, finish)
        else:
            return old_migrate(self, environment, init, finish)

    def old__run_kong_migrations(self, environment, version, init, finish):
        secrets = self.old__get_secrets(environment)
        local_param = ''
        if environment == "local":
            local_param = "--link postgres:postgres --net local_ndla-network"

        command = ("docker run --rm {}".format(local_param) +
                   " -e \"KONG_DATABASE=postgres\"" +
                   " -e \"KONG_PG_HOST={}\"".format(secrets["META_SERVER"]) +
                   " -e \"KONG_PG_PORT={}\"".format(secrets["META_PORT"]) +
                   " -e \"KONG_PG_DATABASE={}\"".format(secrets["META_RESOURCE"]) +
                   " -e \"KONG_PG_USER={}\"".format(secrets["META_USER_NAME"]) +
                   " -e \"KONG_PG_PASSWORD={}\"".format(secrets["META_PASSWORD"]) +
                   " kong:{ver} {cmd}".format(ver=version, cmd=self._get_kong_cmd(init, finish)))

        if environment == "local":
            run_local(command, None)
        else:
            with NDLASSHTunnel(environment, "api-gateway", "localhost", 22) as ssh_tunnel:
                run_remote(command, "ndla@localhost:{}".format(ssh_tunnel.local_bind_port))

    def old__get_secrets(self, environment):
        if environment == "local":
            with open(settings.local_docker_config_file, 'r') as stream:
                yml = yaml.load(stream)
                variables = yml["services"]["api-gateway"]["environment"]
                secrets = {
                    "META_SERVER": self.old__get_variable(variables, "KONG_PG_HOST"),
                    "META_RESOURCE": self.old__get_variable(variables, "KONG_PG_DATABASE"),
                    "META_SCHEMA": self.old__get_variable(variables, "KONG_PG_SCHEMA"),
                    "META_PORT": self.old__get_variable(variables, "KONG_PG_PORT"),
                    "META_USER_NAME": self.old__get_variable(variables, "KONG_PG_USER"),
                    "META_PASSWORD": self.old__get_variable(variables, "KONG_PG_PASSWORD")
                }
        else:
            secrets = S3("{}.secrets.ndla".format(environment), environment).download_as_json("api-gateway.secrets")
        return secrets

    def old__get_variable(self, list, name):
        for variable in list:
            if variable.startswith(name):
                return variable[len(name) + 1:len(variable)]

    def _run_remote_kong_migrations(self, environment, version, init, finish):
        def env_from_secret(env_name, secret_key):
            return {
                "name": env_name,
                "valueFrom": {
                    "secretKeyRef": {
                        "name": "api-gateway-database",
                        "key": secret_key
                    }
                }
            }

        job_name = "kong-{}-migration".format(version)
        migration_job = {
            "apiVersion": "batch/v1",
            "kind": "Job",
            "metadata": {
                "name": job_name
            },
            "spec": {
                "template": {
                    "metadata": {
                        "annotations": {
                            "linkerd.io/inject": "disabled"
                        }
                    },
                    "spec": {
                        "containers": [
                            {
                                "name": "kong-migration",
                                "image": "kong:{version}".format(version=version),
                                "command": shlex.split(self._get_kong_cmd(init, finish)),
                                "env": [
                                    env_from_secret("KONG_PG_HOST", "META_SERVER"),
                                    env_from_secret("KONG_PG_PORT", "META_PORT"),
                                    env_from_secret("KONG_PG_DATABASE", "META_RESOURCE"),
                                    env_from_secret("KONG_PG_USER", "META_USER_NAME"),
                                    env_from_secret("KONG_PG_PASSWORD", "META_PASSWORD"),
                                ]
                            }
                        ],
                        "restartPolicy": "Never",
                    }
                },
                "backoffLimit": 0
            }
        }

        Kubectl(environment).apply(migration_job)

        job = None
        print("Waiting for job to finish", end="")
        for _ in range(120):
            print(".", end="")
            job = Jobs(environment).get(job_name) or {}
            if job.get("status", {}).get("succeeded"):
                break
            time.sleep(0.5)

        if not job:
            raise Exception("Migration job with name {} probably failed.".format(job_name))

        pod_name = next(iter([pod["name"] for pod in Pods(environment).get() if pod["name"].startswith(job_name)]))
        print(Logs(environment).get(pod_name))
        print(Jobs(environment).delete(job_name))

    def _run_local_kong_migrations(self, environment, version, init, finish):
        secrets = self._get_secrets(environment)
        local_param = "--link postgres:postgres --net local_ndla-network"

        command = ("docker run --rm {}".format(local_param) +
                   " -e \"KONG_DATABASE=postgres\"" +
                   " -e \"KONG_PG_HOST={}\"".format(secrets["META_SERVER"]) +
                   " -e \"KONG_PG_PORT={}\"".format(secrets["META_PORT"]) +
                   " -e \"KONG_PG_DATABASE={}\"".format(secrets["META_RESOURCE"]) +
                   " -e \"KONG_PG_USER={}\"".format(secrets["META_USER_NAME"]) +
                   " -e \"KONG_PG_PASSWORD={}\"".format(secrets["META_PASSWORD"]) +
                   " kong:{ver} {cmd}".format(ver=version, cmd=self._get_kong_cmd(init, finish)))

        run_local(command, None)

    def _get_secrets(self, environment):
        if environment == "local":
            with open(settings.local_docker_config_file, 'r') as stream:
                yml = yaml.load(stream)
                variables = yml["services"]["api-gateway"]["environment"]
                secrets = {
                    "META_SERVER": self._get_variable(variables, "KONG_PG_HOST"),
                    "META_RESOURCE": self._get_variable(variables, "KONG_PG_DATABASE"),
                    "META_SCHEMA": self._get_variable(variables, "KONG_PG_SCHEMA"),
                    "META_PORT": self._get_variable(variables, "KONG_PG_PORT"),
                    "META_USER_NAME": self._get_variable(variables, "KONG_PG_USER"),
                    "META_PASSWORD": self._get_variable(variables, "KONG_PG_PASSWORD")
                }
        else:
            secrets = S3("{}.secrets.ndla".format(environment), environment).download_as_json("api-gateway.secrets")
        return secrets

    def _get_variable(self, list, name):
        for variable in list:
            if variable.startswith(name):
                return variable[len(name) + 1:len(variable)]
