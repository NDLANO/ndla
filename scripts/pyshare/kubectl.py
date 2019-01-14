import json
import random
import tempfile
import shlex
import base64
import time
import traceback
from subprocess import Popen, PIPE
from functools import reduce

class Kubectl(object):
    @staticmethod
    def run(pod_name, image_name, command):
        cmd = shlex.split("kubectl run --generator=run-pod/v1 {name} --image {image} --command {cmd} -o json".format(name=pod_name, image=image_name, cmd=command))
        p = Popen(cmd, stdout=PIPE)

        if p.wait() != 0:
            raise Exception("Failed to run container")

        status = json.loads(p.stdout.read())
        name = status["metadata"]["name"]
        for _ in range(10):
            for pod in Kubectl.Pods.get():
                if pod["name"] == name and pod["ready"]:
                    return pod["name"]
            time.sleep(0.1)
        raise Exception("Timed out while waiting for pod to start")

    @staticmethod
    def apply(apply_object):
        with tempfile.NamedTemporaryFile(suffix=".json") as tmp:
            tmp.write(bytes(json.dumps(apply_object, indent=2), "utf-8"))
            tmp.flush()

            name = apply_object.get("metadata", {}).get("name", "unknown")
            print("Applying object", name)

            cmd = shlex.split("kubectl apply -f {filename}".format(filename=tmp.name))
            p = Popen(cmd, stdout=PIPE)
            if p.wait() != 0:
                print("kubectl: failed to apply object: {}".format(p.stdout.read() + p.stderr.read()))

    class Deployments:
        @staticmethod
        def get():
            cmd = shlex.split("kubectl get deployments -o json")
            p = Popen(cmd, stdout=PIPE)
            deployments = json.loads(p.stdout.read())

            ret = []
            for item in deployments["items"]:
                entry = {
                    "name": item["metadata"]["name"],
                    "availableReplicas": item["status"].get("availableReplicas", 0),
                    "readyReplicas": item["status"].get("readyReplicas", 0)
                }
                ret.append(entry)
            return ret

    class Pods:
        @staticmethod
        def get(name=None):
            cmd = shlex.split("kubectl get pods -o json")
            p = Popen(cmd, stdout=PIPE)
            pods = json.loads(p.stdout.read())

            ret = []
            for item in pods["items"]:
                containerStatuses = [container["ready"] for container in item["status"]["containerStatuses"]]
                pod_name = item["metadata"]["name"]
                entry = {
                    "name": pod_name,
                    "ready": reduce(lambda acc, cur: acc and cur, containerStatuses, True)
                }

                if name and name == pod_name:
                    return entry

                ret.append(entry)

            return ret

        @staticmethod
        def delete(pod_name, wait_for_termination=True):
            cmd = shlex.split("kubectl delete pod {}".format(pod_name))
            p = Popen(cmd, stdout=PIPE)
            if wait_for_termination:
                p.wait()

        @staticmethod
        def port_forward(local_port, pod_name, pod_port):
            cmd = shlex.split("kubectl port-forward pods/{pod_name} {local_port}:{pod_port}".format(pod_name=pod_name, local_port=local_port, pod_port=pod_port))
            return Popen(cmd, stdout=PIPE)

        class PortForward:
            def __init__(self, env_name, pod_name, pod_port):
                selected_pod = next(iter([pod["name"] for pod in Kubectl.Pods.get() if pod_name in pod["name"]]), None)
                if not selected_pod:
                    raise Exception("Could not find any pods with name {}".format(pod_name))

                self.env_name = env_name
                self.pod_name = selected_pod
                self.pod_port = pod_port
                self.local_port = random.randint(20000, 40000)
                self.local_host = "localhost"

            def __enter__(self):
                self.p = Kubectl.Pods.port_forward(self.local_port, self.pod_name, self.pod_port)
                self.status = self.p.stdout.read(70)
                return self

            def __exit__(self, exc_type, exc_val, exc_tb):
                if exc_type and exc_val and exc_tb:
                    traceback.print_tb(exc_tb)
                    print(exc_val)

                self.p.kill()

    class ConfigMaps:
        @staticmethod
        def get(name):
            cmd = shlex.split("kubectl get configmaps {} -o json".format(name))
            p = Popen(cmd, stdout=PIPE)
            configmap = json.loads(p.stdout.read())

            if not configmap:
                return

            return {
                "name": name,
                "data": configmap["data"]
            }

        @staticmethod
        def apply(name, data):
            secret = {
                "apiVersion": "v1",
                "kind": "ConfigMap",
                "metadata": {
                    "name": name
                },
                "data": data
            }

            return Kubectl.apply(secret)

    class Secrets:
        @staticmethod
        def get(name):
            cmd = shlex.split("kubectl get secrets -o json")
            p = Popen(cmd, stdout=PIPE)
            secrets = json.loads(p.stdout.read())

            for secret in secrets["secrets"]:
                secret_name = secret["metadata"]["name"],
                if secret_name != name:
                    return {
                        "name": secret_name,
                        "data": Kubectl.Secrets.decode(secret["data"])
                    }

        @staticmethod
        def update(name, data):
            data = Kubectl.Secrets.encode(data)
            cmd = shlex.split("kubectl patch secret {name} -p '{data}'".format(name=name, data=json.dumps(data)))

            p = Popen(cmd, stdout=PIPE)
            if p.wait() != 0:
                print("Failed to update secret: ".format(p.stdout.read()))

        @staticmethod
        def apply(name, data):
            secret = {
                "apiVersion": "v1",
                "kind": "Secret",
                "metadata": {
                    "name": name
                },
                "data": Kubectl.Secrets.encode(data)
            }

            return Kubectl.apply(secret)

        @staticmethod
        def encode(secrets):
            secrets = {**secrets}
            for key in secrets.keys():
                secrets[key] = base64.b64encode(bytes(secrets[key], "utf-8")).decode("utf-8")

            return secrets

        @staticmethod
        def decode(secrets):
            secrets = {**secrets}
            for key in secrets.keys():
                secrets[key] = str(base64.b64decode(secrets[key]))

            return secrets


    class Jobs:
        @staticmethod
        def get(name=None):
            cmd = shlex.split("kubectl get jobs -o json")
            p = Popen(cmd, stdout=PIPE)
            jobs = json.loads(p.stdout.read())

            ret = []
            for job in jobs["items"]:
                job_name = job["metadata"]["name"]
                entry = {
                    "name": job_name,
                    "status": {
                        "startTime": job["status"].get("startTime"),
                        "completionTime": job["status"].get("completionTime"),
                        "succeeded": job["status"].get("succeeded", 0) > 0
                    }
                }

                if name and name == job_name:
                    return entry

                ret.append(entry)

            return ret

        @staticmethod
        def delete(job_name):
            cmd = shlex.split("kubectl delete jobs {}".format(job_name))
            p = Popen(cmd, stdout=PIPE)
            p.wait()
            return p.stdout.read().decode("utf-8")

    class Logs:
        @staticmethod
        def get(pod_name):
            cmd = shlex.split("kubectl logs {}".format(pod_name))
            p = Popen(cmd, stdout=PIPE)
            p.wait()
            return p.stdout.read().decode("utf-8")

