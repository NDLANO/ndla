import json
import random
import tempfile
import shlex
import base64
import time
import traceback
import socket
import os
from os import _Environ
from typing import List, Any, Dict, NoReturn, Optional, cast
from typing_extensions import Self

import tabulate
import re
import subprocess
from time import sleep
from subprocess import Popen, PIPE
from .ndla_utils import info_message, warning_message, fail_with_message


def get_config_env(env: str) -> _Environ[str]:
    return os.environ


def format_pod_list(pods: list[Any] | dict[Any, Any]) -> str:
    headers = ["#"] + list(pods[0].keys())
    rows = [[num] + list(pod.values()) for num, pod in enumerate(pods)]
    return tabulate.tabulate(rows, headers, tablefmt="plain")


def stdout_to_json_dict(p: Popen[bytes]) -> dict[Any, Any]:
    if p.stdout:
        return cast(dict[Any, Any], json.loads(p.stdout.read()))
    return {}


class Kubectl(object):
    def __init__(self, context: str, verbose: bool = False):
        self.context = context
        self.verbose = verbose
        self.kubectl_cmd = "kubectl --context {}".format(context)

    def _run(
        self,
        args_string: str,
        namespace: Optional[str] = None,
        capture_output: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        namespace_str = f"-n {namespace} " if namespace else ""
        cmd = self._build_command(f"{namespace_str}{args_string}")
        return subprocess.run(
            cmd,
            check=True,
            capture_output=capture_output,
            text=True,
            env=get_config_env(self.context),
        )

    def _build_command(self, args_string: str) -> list[str]:
        cmd = "{kubectl} {args}".format(kubectl=self.kubectl_cmd, args=args_string)
        return shlex.split(cmd)

    def fail_from_kubectl(self, exc: subprocess.CalledProcessError) -> NoReturn:
        stdout = exc.stdout if isinstance(exc.stdout, str) else ""
        stderr = exc.stderr if isinstance(exc.stderr, str) else ""
        message = (stderr or stdout or str(exc)).strip()
        cmd = exc.cmd
        if isinstance(cmd, list):
            cmd_str = " ".join(str(part) for part in cmd)
        else:
            cmd_str = str(cmd)
        fail_with_message(
            f"kubectl command '{cmd_str}' failed with exit code {exc.returncode}: {message}"
        )

    def _execute_command(
        self,
        cmd: list[str] | str,
        stdout: int | None = PIPE,
        stderr: int | None = None,
        shell: bool = False,
    ) -> Popen[bytes]:
        if self.verbose:
            print("'{}'".format("' '".join(cmd)))

        env_dict = get_config_env(self.context)
        p = Popen(cmd, stdout=stdout, stderr=stderr, env=env_dict, shell=shell)
        return p

    def run(self, pod_name: str, image_name: str, command: str) -> str:
        cmd = self._build_command(
            "run {name} --image {image} --command {cmd} -o json".format(
                name=pod_name, image=image_name, cmd=command
            )
        )
        p = self._execute_command(cmd)

        if p.wait() != 0 or not p.stdout:
            raise Exception("Failed to run container")

        status = json.loads(p.stdout.read())
        name = status["metadata"]["name"]
        for _ in range(100):
            for pod in Pods(self.context).get():
                if pod["name"] == name and pod["ready"]:
                    return cast(str, pod["name"])
            time.sleep(0.1)
        raise Exception("Timed out while waiting for pod to start")

    def apply_raw(self, apply_string: str) -> bool:
        with tempfile.NamedTemporaryFile(suffix=".yml") as tmp:
            tmp.write(bytes(apply_string, "utf-8"))
            tmp.flush()

            info_message(f"Kubectl: Applying raw temporary file {tmp.name}")

            cmd = self._build_command("apply -f {filename}".format(filename=tmp.name))
            p = self._execute_command(cmd)
            if p.wait() != 0:
                out = p.stdout and p.stdout.read()
                err = p.stderr and p.stderr.read()
                print(f"kubectl: failed to apply object: {out!r}{err!r}")
                return False

            return True

    def apply(self, apply_object: dict[Any, Any]) -> bool:
        with tempfile.NamedTemporaryFile(suffix=".json") as tmp:
            tmp.write(bytes(json.dumps(apply_object, indent=2), "utf-8"))
            tmp.flush()

            name = apply_object.get("metadata", {}).get("name", "unknown")
            info_message(f"Kubectl: Applying object {name}")

            cmd = self._build_command("apply -f {filename}".format(filename=tmp.name))
            p = self._execute_command(cmd, stdout=PIPE, stderr=PIPE)
            out, err = p.communicate()

            if p.returncode != 0:
                warning_message("kubectl: failed to apply object: ")
                if out:
                    warning_message(f"\t{str(out, 'utf-8')}")
                if err:
                    warning_message(f"\t{str(err, 'utf-8')}")
                return False

            return True

    def delete(self, apply_object: dict[Any, Any]) -> bool:
        with tempfile.NamedTemporaryFile(suffix=".json") as tmp:
            tmp.write(bytes(json.dumps(apply_object, indent=2), "utf-8"))
            tmp.flush()

            name = apply_object.get("metadata", {}).get("name", "unknown")
            info_message(f"Kubectl: Deleting object {name}")

            cmd = self._build_command("delete -f {filename}".format(filename=tmp.name))
            p = self._execute_command(cmd, stdout=PIPE, stderr=PIPE)
            out, err = p.communicate()

            if p.returncode != 0:
                warning_message("kubectl: failed to apply object: ")
                if out:
                    warning_message(f"\t{str(out, 'utf-8')}")
                if err:
                    warning_message(f"\t{str(err, 'utf-8')}")
                return False

            return True

    def execute_raw(self, command: str) -> bool:
        cmd = self._build_command(command)
        info_message("Executing command: '{}'".format(" ".join(cmd)))
        p = self._execute_command(cmd)
        if p.wait() != 0:
            out = p.stdout and p.stdout.read()
            err = p.stderr and p.stderr.read()
            print(f"kubectl: failed to execute command, output was: '{out!r}{err!r}'")
            return False
        return True

    def get_deployment(
        self, name: str, namespace: Optional[str] = None
    ) -> Dict[Any, Any]:
        proc = self._run(
            f"get deployment {name} -o json",
            namespace=namespace,
            capture_output=True,
        )
        if not proc.stdout:
            raise RuntimeError(f"kubectl get deployment {name} returned no output.")
        return cast(Dict[Any, Any], json.loads(proc.stdout))

    def get_cronjob(self, name: str, namespace: Optional[str] = None) -> Dict[Any, Any]:
        proc = self._run(
            f"get cronjob {name} -o json",
            namespace=namespace,
            capture_output=True,
        )
        if not proc.stdout:
            raise RuntimeError(f"kubectl get cronjob {name} returned no output.")
        return cast(Dict[Any, Any], json.loads(proc.stdout))

    def get_cronjob_names(
        self, selector: str, namespace: Optional[str] = None
    ) -> list[str]:
        proc = self._run(
            f"get cronjobs -l {selector} -o json",
            namespace=namespace,
            capture_output=True,
        )
        items = json.loads(proc.stdout or "{}").get("items", [])
        return [str(item["metadata"]["name"]) for item in items]

    def set_deployment_image(
        self,
        name: str,
        container: str,
        image: str,
        namespace: Optional[str] = None,
    ) -> None:
        self._run(
            f"set image deployment/{name} {container}={image}",
            namespace=namespace,
        )

    def set_cronjob_image(
        self,
        name: str,
        container: str,
        image: str,
        namespace: Optional[str] = None,
    ) -> None:
        self._run(
            f"set image cronjob/{name} {container}={image}",
            namespace=namespace,
        )

    def annotate_deployment(
        self,
        name: str,
        annotations: Dict[str, str],
        namespace: Optional[str] = None,
        overwrite: bool = True,
    ) -> None:
        if not annotations:
            return
        annotations_str = " ".join(
            shlex.quote(f"{key}={value}") for key, value in annotations.items()
        )
        overwrite_flag = " --overwrite" if overwrite else ""
        self._run(
            f"annotate deployment {name} {annotations_str}{overwrite_flag}",
            namespace=namespace,
        )

    def annotate_cronjob(
        self,
        name: str,
        annotations: Dict[str, str],
        namespace: Optional[str] = None,
        overwrite: bool = True,
    ) -> None:
        if not annotations:
            return
        annotations_str = " ".join(
            shlex.quote(f"{key}={value}") for key, value in annotations.items()
        )
        overwrite_flag = " --overwrite" if overwrite else ""
        self._run(
            f"annotate cronjob {name} {annotations_str}{overwrite_flag}",
            namespace=namespace,
        )

    def restart_deployment(self, name: str, namespace: Optional[str] = None) -> None:
        self._run(
            f"rollout restart deployment/{name}",
            namespace=namespace,
        )

    def wait_for_deployment_rollout(
        self, name: str, timeout: str, namespace: Optional[str] = None
    ) -> None:
        self._run(
            f"rollout status deployment/{name} --timeout={timeout}",
            namespace=namespace,
        )

    def wait_for_pod_ready(
        self, name: str, timeout: str = "300s", namespace: Optional[str] = None
    ) -> None:
        self._run(
            f"wait --for=condition=Ready pod/{name} --timeout={timeout}",
            namespace=namespace,
        )

    def list_deployments(
        self,
        namespace: Optional[str] = None,
        all_namespaces: bool = False,
    ) -> list[dict[Any, Any]]:
        args = "get deployments -o json"
        if all_namespaces:
            args = f"{args} -A"
            namespace = None

        proc = self._run(args, namespace=namespace, capture_output=True)
        if not proc.stdout:
            return []

        data = json.loads(proc.stdout)
        items = data.get("items", [])
        return cast(list[dict[Any, Any]], items)


class Deployments(Kubectl):
    def __init__(self, context: str, verbose: bool = False):
        super().__init__(context, verbose)

    def get(self) -> List[dict[Any, Any]]:
        cmd = self._build_command("get deployments -o json")
        p = self._execute_command(cmd)
        if not p.stdout:
            raise Exception("Failed to get deployments")
        deployments = json.loads(p.stdout.read())

        ret = []
        for item in deployments["items"]:
            entry = {
                "name": item["metadata"]["name"],
                "availableReplicas": item["status"].get("availableReplicas", 0),
                "readyReplicas": item["status"].get("readyReplicas", 0),
            }
            ret.append(entry)
        return ret


class Nodes(Kubectl):
    def __init__(self, context: str, verbose: bool = False):
        super().__init__(context, verbose)

    def list(self) -> List[dict[Any, Any]]:
        cmd = self._build_command("get nodes -o json")
        p = self._execute_command(cmd)
        out, err = p.communicate()
        if p.returncode == 0:
            nodes = json.loads(out)
            return cast(list[dict[Any, Any]], nodes.get("items", []))
        else:
            warning_message(
                f"Something happened when listing nodes. Exit code was: {p.returncode}, and output was:"
            )
            print(out)
            print(err)
            return []

    def cordon_node(self, node_name: str) -> bool:
        cmd = self._build_command(f"cordon {node_name}")
        proc = self._execute_command(cmd, stdout=None, stderr=None)
        retcode = proc.wait()

        return retcode == 0

    def drain_node(self, node_name: str) -> bool:
        cmd = self._build_command(
            f"drain {node_name} --ignore-daemonsets --delete-emptydir-data"
        )
        proc = self._execute_command(cmd, stdout=None, stderr=None)
        retcode = proc.wait()

        return retcode == 0

    def delete_node(self, node_name: str) -> bool:
        cmd = self._build_command(f"delete node {node_name}")
        proc = self._execute_command(cmd, stdout=None, stderr=None)
        retcode = proc.wait()

        return retcode == 0

    def get_non_ready_nodes(self) -> List[str]:
        nodes = self.list()
        non_ready_nodes = []

        for node in nodes:
            node_name = node.get("metadata", {}).get("name")
            status_conditions = node.get("status", {}).get("conditions", [])
            is_node_ready = False

            for condition in status_conditions:
                if (
                    condition.get("type") == "Ready"
                    and condition.get("status") == "True"
                ):
                    is_node_ready = True
                    break

            if not is_node_ready and node_name:
                non_ready_nodes.append(node_name)
        return non_ready_nodes


class Pods(Kubectl):
    def __init__(self, context: str, verbose: bool = False):
        super().__init__(context, verbose)

    def get(self, name: str | None = None) -> dict[Any, Any] | List[dict[Any, Any]]:
        cmd = self._build_command("get pods -o json")
        p = self._execute_command(cmd)
        pods = stdout_to_json_dict(p)

        ret = []
        for item in pods["items"]:
            container_statuses = [
                container.get("ready", False)
                for container in item.get("status", {}).get("containerStatuses", [])
            ]
            pod_name = item["metadata"]["name"]
            all_containers_ready = set(container_statuses) == {True}
            owners = item["metadata"].get("ownerReferences", [])

            entry = {
                "name": pod_name,
                "ready": all_containers_ready,
                "job": any(owner.get("kind") == "Job" for owner in owners),
            }

            if name and name == pod_name:
                return entry

            ret.append(entry)

        return ret

    def exec(self, pod_name: str, command: str = "sh") -> int:
        cmd = self._build_command(f"exec -it {pod_name} -- {command}")
        p = subprocess.call(cmd)
        return p

    def delete_pod(self, pod_name: str, wait_for_termination: bool = True) -> None:
        cmd = self._build_command("delete pod {}".format(pod_name))
        p = self._execute_command(cmd)
        if wait_for_termination:
            p.wait()

    def port_forward(
        self, local_port: int, pod_name: str, pod_port: int
    ) -> Popen[bytes]:
        cmd = self._build_command(
            "port-forward pods/{pod_name} {local_port}:{pod_port}".format(
                pod_name=pod_name, local_port=local_port, pod_port=pod_port
            )
        )
        p = self._execute_command(cmd)
        return p

    class PortForward:
        def __init__(
            self,
            env_name: str,
            pod_name: str,
            pod_port: int,
            local_port: int | None = None,
        ):
            matching_pods = [
                pod for pod in Pods(env_name).get() if pod["name"].startswith(pod_name)
            ]
            # Prefer ready pods not run by a Job, as standalone job pods share the name prefix of their component.
            # Running job pods have no readiness probe, so they are ready without serving anything.
            selected_pod: str | None = min(
                matching_pods,
                key=lambda pod: (pod["job"], not pod["ready"]),
                default={},
            ).get("name")
            if not selected_pod:
                raise Exception("Could not find any pods with name {}".format(pod_name))

            self.p: Popen[bytes] | None = None
            self.env_name = env_name
            self.pod_name = selected_pod
            self.pod_port = pod_port
            self.local_bind_port = local_port or random.randint(20000, 40000)
            self.local_bind_address = "localhost"
            self.pod_obj = Pods(self.env_name)

            # These are just here for compatibility with PortForward in ssh_utils
            self.remote_host = self.pod_name
            self.remote_port = self.pod_port

        def __enter__(self) -> Self:
            return self.start()

        def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
            if exc_type and exc_val and exc_tb:
                traceback.print_tb(exc_tb)
                print(exc_val)
            self.close()

        def __retry_until_running(self, retry_limit: int = 20) -> bool:
            if retry_limit < 1:
                msg = f"Failed to port-forward {self}..."
                warning_message(msg)
                raise Exception(msg)

            self.p = self.pod_obj.port_forward(
                self.local_bind_port, self.pod_name, self.pod_port
            )
            sleep(2)
            returned = self.p.poll()

            if returned is not None:
                info_message(
                    f"Got '{returned}' exit code from port-forwarding command, retrying {retry_limit} more times..."
                )
                return self.__retry_until_running(retry_limit - 1)
            return True

        def start(self) -> Self:
            self.__retry_until_running()
            self.__wait_for_socket_to_open()
            return self

        def close(self) -> None:
            if self.p:
                self.p.kill()

        def __wait_for_socket_to_open(self) -> bool:
            retry = 0
            retry_limit = 20
            for retry in range(1, retry_limit + 1):
                results = []

                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                result = sock.connect_ex(
                    (self.local_bind_address, self.local_bind_port)
                )
                sock.close()
                results.append(result)

                if len([x for x in results if x != 0]) == 0:
                    return True

                sleep(0.3)

            raise Exception(
                "Socket for {tunnel} could not be connected to after {retries} retries...".format(
                    tunnel=self, retries=retry
                )
            )


class ConfigMaps(Kubectl):
    def __init__(self, context: str, verbose: bool = False):
        super().__init__(context, verbose)

    def list(self) -> List[str]:
        cmd = self._build_command("get configmaps -o json")
        p = self._execute_command(cmd)
        try:
            configmaps = stdout_to_json_dict(p)
            return [(s["metadata"]["name"]) for s in configmaps["items"]]
        except json.decoder.JSONDecodeError:
            return []

    def get_multiple(self, regex: str) -> List[dict[Any, Any]]:
        cmd = self._build_command("get configmaps -o json")
        p = self._execute_command(cmd)
        try:
            configmaps = stdout_to_json_dict(p)

            filtered = filter(
                lambda cm: re.search(regex, cm.get("metadata", {}).get("name", "")),
                configmaps["items"],
            )
            return [
                {"name": cm["metadata"]["name"], "data": cm.get("data")}
                for cm in filtered
            ]
        except json.decoder.JSONDecodeError:
            return []

    def get(self, name: str) -> dict[Any, Any] | None:
        cmd = self._build_command("get configmaps {} -o json".format(name))
        p = self._execute_command(cmd)
        configmap = stdout_to_json_dict(p)

        if not configmap:
            return None

        return {"name": name, "data": configmap["data"]}

    def apply_configmap(self, name: str, data: dict[Any, Any]) -> bool:
        return super().apply(
            {
                "apiVersion": "v1",
                "kind": "ConfigMap",
                "metadata": {"name": name},
                "data": data,
            }
        )

    def get_common_key(self, key: str) -> str | None:
        cm = self.get("common")
        if cm:
            return cast(str | None, cm.get("data", {}).get(key))
        return None


class Secrets(Kubectl):
    def __init__(self, context: str, verbose: bool = False):
        super().__init__(context, verbose)

    def list(self) -> List[str]:
        cmd = self._build_command("get secret -o json")
        p = self._execute_command(cmd)
        try:
            secret = stdout_to_json_dict(p)
            return [(s["metadata"]["name"]) for s in secret["items"]]
        except json.decoder.JSONDecodeError:
            return []

    def get_multiple(self, regex: str) -> List[dict[Any, Any]]:
        cmd = self._build_command("get secret -o json")
        p = self._execute_command(cmd)
        try:
            secrets = stdout_to_json_dict(p)

            filtered = filter(
                lambda s: re.search(regex, s.get("metadata", {}).get("name", "")),
                secrets["items"],
            )
            return [
                {
                    "name": s["metadata"]["name"],
                    "data": Secrets.decode(s.get("data", {})),
                }
                for s in filtered
            ]
        except json.decoder.JSONDecodeError:
            return []

    def get(self, name: str, namespace: str | None = None) -> dict[Any, Any]:
        namespace_str = namespace and f"-n {namespace} " or ""
        cmd = self._build_command(f"{namespace_str}get secret {name} -o json")
        p = self._execute_command(cmd)
        try:
            secret = stdout_to_json_dict(p)
            secret_name = secret["metadata"]["name"]
            if secret_name == name:
                return {"name": secret_name, "data": Secrets.decode(secret["data"])}
        except json.decoder.JSONDecodeError:
            return {}
        return {}

    def update(self, name: str, data: dict[Any, Any]) -> None:
        data = Secrets.encode(data)
        cmd = self._build_command(
            "patch secret {name} -p '{data}'".format(name=name, data=json.dumps(data))
        )

        p = self._execute_command(cmd)
        if p.wait() != 0:
            out = p.stdout and p.stdout.read()
            print(f"Failed to update secret: {out!r}")

    def apply_secret(
        self, name: str, data: dict[Any, Any], namespace: str = "default"
    ) -> bool:
        return super().apply(
            {
                "apiVersion": "v1",
                "kind": "Secret",
                "metadata": {"name": name, "namespace": namespace},
                "data": Secrets.encode(data),
            }
        )

    @staticmethod
    def encode(secrets: dict[Any, Any]) -> dict[Any, Any]:
        for key in secrets.keys():
            to_encode = bytes(str(secrets[key]), "utf-8")
            secrets[key] = base64.b64encode(to_encode).decode("utf-8")
        return secrets

    @staticmethod
    def decode(secrets: dict[Any, Any]) -> dict[Any, Any]:
        for key in secrets:
            secrets[key] = str(base64.b64decode(secrets[key]), "utf-8")

        return secrets


class Jobs(Kubectl):
    def __init__(self, context: str, verbose: bool = False):
        super().__init__(context, verbose)

    def get(self, name: str | None = None) -> dict[Any, Any]:
        cmd = self._build_command("get jobs -o json")
        p = self._execute_command(cmd)
        jobs = stdout_to_json_dict(p)

        for job in jobs["items"]:
            job_name = job["metadata"]["name"]
            entry = {
                "name": job_name,
                "status": {
                    "startTime": job["status"].get("startTime"),
                    "completionTime": job["status"].get("completionTime"),
                    "succeeded": job["status"].get("succeeded", 0) > 0,
                },
            }

            if name and name == job_name:
                return entry
        return {}

    def get_job(self, name: str, namespace: str | None = None) -> dict[Any, Any]:
        proc = self._run(
            f"get job {name} -o json",
            namespace=namespace,
            capture_output=True,
        )
        if not proc.stdout:
            raise RuntimeError(f"kubectl get job {name} returned no output.")
        return cast(dict[Any, Any], json.loads(proc.stdout))

    def follow_logs(
        self,
        name: str,
        namespace: str | None = None,
        pod_running_timeout: str = "10m",
    ) -> None:
        """Stream the logs of a job, waiting for its pod to start running."""
        self._run(
            f"logs --follow --pod-running-timeout={pod_running_timeout} job/{name}",
            namespace=namespace,
        )

    def delete_job(self, job_name: str) -> str:
        cmd = self._build_command("delete jobs {}".format(job_name))
        p = self._execute_command(cmd)
        p.wait()
        if not p.stdout:
            raise Exception(
                "Failed to read output after attempting to delete job. State is unknown."
            )
        return p.stdout.read().decode("utf-8")


class Logs(Kubectl):
    def __init__(self, context: str, verbose: bool = False):
        super().__init__(context, verbose)

    def get(self, pod_name: str) -> str:
        cmd = self._build_command("logs {}".format(pod_name))
        p = self._execute_command(cmd)
        p.wait()
        if not p.stdout:
            raise Exception("Failed to read output of logs command")
        return p.stdout.read().decode("utf-8")
