import json
from subprocess import Popen, PIPE
import tempfile
import shlex
import base64
from functools import reduce
import time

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
    def port_forward(local_port, pod_name, pod_port):
        cmd = shlex.split("kubectl port-forward pods/{pod_name} {local_port}:{pod_port}".format(pod_name=pod_name, local_port=local_port, pod_port=pod_port))
        return Popen(cmd, stdout=PIPE)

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
        def get():
            cmd = shlex.split("kubectl get pods -o json")
            p = Popen(cmd, stdout=PIPE)
            pods = json.loads(p.stdout.read())

            ret = []
            for item in pods["items"]:
                containerStatuses = [container["ready"] for container in item["status"]["containerStatuses"]]
                entry = {
                    "name": item["metadata"]["name"],
                    "ready": reduce(lambda acc, cur: acc and cur, containerStatuses, True)
                }
                ret.append(entry)

            return ret

        @staticmethod
        def delete(pod_name, wait_for_termination=True):
            cmd = shlex.split("kubectl delete pod {}".format(pod_name))
            p = Popen(cmd, stdout=PIPE)
            if wait_for_termination:
                p.wait()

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

            with tempfile.NamedTemporaryFile(suffix=".json") as tmp:
                tmp.write(bytes(json.dumps(secret, indent=2), "utf-8"))
                tmp.flush()

                print("Applying secret", name)
                cmd = shlex.split("kubectl apply -f {filename}".format(filename=tmp.name))
                p = Popen(cmd, stdout=PIPE)
                if p.wait() != 0:
                    print("Failed to create secret: ".format(p.stdout.read()))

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

