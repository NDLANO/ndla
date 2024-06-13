import shlex
import sys
import time
from typing import Any, cast, List

import requests
from requests import Response
from ruamel import yaml

from .model.api_gateway_config_models import kong_config_from_config_file
from .. import ndla_settings as settings
from ..Mocktunnel import Mocktunnel
from ..kubectl import Kubectl, Jobs, Logs, Pods
from ..ndla_utils import warning_message, run_local, info_message
from ..s3 import S3


class ApiGateway(object):
    def __init__(self, env_name: str, tunnel: Pods.PortForward | Mocktunnel):
        self.env_name = env_name
        self.tunnel = tunnel

    def get(self, path: str, query_params: dict[str, Any] | None = None) -> Response:
        return requests.get(self.api_gateway_url(path), query_params)

    def delete(self, path: str) -> Response:
        return requests.delete(self.api_gateway_url(path))

    def post(self, path: str, data: dict[Any, Any]) -> Response:
        return requests.post(self.api_gateway_url(path), json=data)

    def wait_for_api_gateway_to_become_available(self) -> None:
        sleep_between_tries = 2
        number_of_tries = 150
        attempt = 1

        def wait_and_show_progress() -> int:
            sys.stdout.write(".")
            sys.stdout.flush()
            time.sleep(sleep_between_tries)
            return 1

        sys.stdout.write(
            "Waiting (max {} seconds) for api-gateway to become available ".format(
                sleep_between_tries * number_of_tries
            )
        )
        sys.stdout.flush()
        while attempt <= number_of_tries:
            try:
                if (
                    requests.get(self.api_gateway_url("/status"), timeout=1).status_code
                    == 200
                ):
                    print("")
                    return
                else:
                    attempt += wait_and_show_progress()
            except requests.exceptions.Timeout:
                attempt += wait_and_show_progress()
            except requests.exceptions.ConnectionError:
                attempt += wait_and_show_progress()

        warning_message(
            "Not able to contact api-gateway after {} seconds. Aborting".format(
                sleep_between_tries * number_of_tries
            )
        )

    def api_gateway_url(self, context_path: str) -> str:
        if not self.tunnel:
            raise Exception("No tunnel provided when generating api_gateway_url.")

        return "http://{}:{}{}".format(
            self.tunnel.local_bind_address,
            self.tunnel.local_bind_port,
            context_path,
        )

    def _get_kong_cmd(self, init: bool, finish: bool) -> str:
        if init and finish:
            info_message(
                "Both initialize and finish set, that doesn't make sense. Assuming init."
            )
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

    def __get_deployed_version_if_up(self) -> str | int:
        try:
            return cast(str, self.get("/").json()["version"])
        except Exception:
            return 0

    def migrate(self, environment: str, init: bool, finish: bool, version: str) -> None:
        if not version:
            version = kong_config_from_config_file().kong.version

        deployed = self.__get_deployed_version_if_up()

        print("Migrating kong version from {} to {}".format(deployed, version))
        if self.env_name == "local":
            self._run_local_kong_migrations(environment, version, init, finish)
        else:
            self._run_remote_kong_migrations(environment, version, init, finish)

    def _run_remote_kong_migrations(
        self, environment: str, version: str, init: bool, finish: bool
    ) -> None:
        def env_from_secret(env_name: str, secret_key: str) -> dict[Any, Any]:
            return {
                "name": env_name,
                "valueFrom": {
                    "secretKeyRef": {"name": "api-gateway-database", "key": secret_key}
                },
            }

        job_name = "kong-{}-migration".format(version)
        migration_job = {
            "apiVersion": "batch/v1",
            "kind": "Job",
            "metadata": {"name": job_name},
            "spec": {
                "template": {
                    "metadata": {"annotations": {"linkerd.io/inject": "disabled"}},
                    "spec": {
                        "containers": [
                            {
                                "name": "kong-migration",
                                "image": "kong:{version}".format(version=version),
                                "command": shlex.split(
                                    self._get_kong_cmd(init, finish)
                                ),
                                "env": [
                                    env_from_secret("KONG_PG_HOST", "META_SERVER"),
                                    env_from_secret("KONG_PG_PORT", "META_PORT"),
                                    env_from_secret(
                                        "KONG_PG_DATABASE", "META_RESOURCE"
                                    ),
                                    env_from_secret("KONG_PG_USER", "META_USER_NAME"),
                                    env_from_secret(
                                        "KONG_PG_PASSWORD", "META_PASSWORD"
                                    ),
                                ],
                            }
                        ],
                        "restartPolicy": "Never",
                    },
                },
                "backoffLimit": 0,
            },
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
            raise Exception(
                "Migration job with name {} probably failed.".format(job_name)
            )

        pod_name = next(
            iter(
                [
                    pod["name"]
                    for pod in Pods(environment).get()
                    if pod["name"].startswith(job_name)
                ]
            )
        )
        print(Logs(environment).get(pod_name))
        print(Jobs(environment).delete_job(job_name))

    def _run_local_kong_migrations(
        self, environment: str, version: str, init: bool, finish: bool
    ) -> None:
        secrets = self._get_secrets(environment)
        local_param = "--link postgres:postgres --net local_ndla-network"

        command = (
            "docker run --rm {}".format(local_param)
            + ' -e "KONG_DATABASE=postgres"'
            + ' -e "KONG_PG_HOST={}"'.format(secrets["META_SERVER"])
            + ' -e "KONG_PG_PORT={}"'.format(secrets["META_PORT"])
            + ' -e "KONG_PG_DATABASE={}"'.format(secrets["META_RESOURCE"])
            + ' -e "KONG_PG_USER={}"'.format(secrets["META_USER_NAME"])
            + ' -e "KONG_PG_PASSWORD={}"'.format(secrets["META_PASSWORD"])
            + " kong:{ver} {cmd}".format(
                ver=version, cmd=self._get_kong_cmd(init, finish)
            )
        )

        run_local(command, None)

    def _get_secrets(self, environment: str) -> dict[Any, Any]:
        if environment == "local":
            with open(settings.local_docker_config_file, "r") as stream:
                yml = yaml.safe_load(stream)
                variables = yml["services"]["api-gateway"]["environment"]
                return {
                    "META_SERVER": self._get_variable(variables, "KONG_PG_HOST"),
                    "META_RESOURCE": self._get_variable(variables, "KONG_PG_DATABASE"),
                    "META_SCHEMA": self._get_variable(variables, "KONG_PG_SCHEMA"),
                    "META_PORT": self._get_variable(variables, "KONG_PG_PORT"),
                    "META_USER_NAME": self._get_variable(variables, "KONG_PG_USER"),
                    "META_PASSWORD": self._get_variable(variables, "KONG_PG_PASSWORD"),
                }
        else:
            with S3("{}.secrets.ndla".format(environment), environment) as s3client:
                return s3client.download_as_json("api-gateway.secrets")

    def _get_variable(self, list: List[str], name: str) -> str | None:
        for variable in list:
            if variable.startswith(name):
                return variable[len(name) + 1 : len(variable)]
        return None
