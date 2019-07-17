import json
import subprocess
import os

from . import ndla_settings as settings
from .ndla_utils import cd, warning_message
from .ndla_boto3 import AWSClient


class TerraformOutput(object):
    env = None
    _all_cached = None

    def __init__(self, env):
        self.env = env

    def _all(self):
        def new_all():
            if self._all_cached:
                return self._all_cached
            output_dict = {}
            with cd(os.path.join(settings.terraform_env_dir(self.env), self.env)):
                with AWSClient(self.env):
                    out = subprocess.check_output("terraform output -json", shell=True)
                outputs = json.loads(out)

            for output_name, output_body in outputs.items():
                output_dict[output_name] = output_body.get('value')

            self._all_cached = output_dict
            return output_dict

        def old_all():
            if self._all_cached:
                return self._all_cached
            output_dict = {}
            with TerraformWorkspace.in_workspace(settings.terraform_env_dir(self.env), self.env):
                with AWSClient(self.env):
                    out = subprocess.check_output("terraform output -json", shell=True)
            outputs = json.loads(out)

            for output_name, output_body in outputs.items():
                output_dict[output_name] = output_body.get('value')

            self._all_cached = output_dict
            return output_dict

        if settings.env_is_k8s_enabled(self.env):
            return new_all()
        else:
            return old_all()

    def get(self, variable):
        return self._all().get(variable)

    def databases(self):
        def new_databases():
            return self.get("postgres_configs")

        def old_databases():
            return {key: value for key, value in list(self._all().items()) if
                    "postgres" in key and len(value.get('database', "")) > 0}

        if settings.env_is_k8s_enabled(self.env):
            return new_databases()
        else:
            return old_databases()

    def elasticsearch_endpoints(self):
        outputs = self._all()
        return {
            "region": outputs.get("aws_region", "eu-central-1"),
            "endpoints": outputs.get("elasticsearch_hostnames")
        }

    def endpoints(self):
        def old_endpoints():
            return {key.replace("-endpoint", ""): "http://{}".format(value) for key, value in list(self._all().items())
                    if
                    "endpoint" in key and len(value) > 0}

        def new_endpoints():
            warning_message(
                "Since kubernetes setup requires no infrastructure setup for standalone components, endpoints should be generated from services rather than terraform.")
            return {}

        if settings.env_is_k8s_enabled(self.env):
            return new_endpoints()
        else:
            return old_endpoints()

    def grafana(self):
        return {key: value for key, value in list(self._all().items()) if "grafana_access" in key and len(value) > 0}

    def is_root_module(self, module):
        def new_is_root_module(module):
            path = module["path"]
            return len(path) <= 3

        def old_is_root_module(module):
            path = module["path"]
            return len(path) == 1 and path[0] == "root"

        if settings.env_is_k8s_enabled(self.env):
            return new_is_root_module(module)
        else:
            return old_is_root_module(module)

    @staticmethod
    def outputs_from_module(x):
        return x["outputs"]


class TerraformWorkspace:
    @staticmethod
    def current_workspace():
        cmd = subprocess.Popen("terraform workspace show", shell=True, stdout=subprocess.PIPE)
        return cmd.stdout.read().rstrip().decode("utf-8")

    @staticmethod
    def select_workspace(workspace):
        cmd = subprocess.Popen("terraform workspace select {}".format(workspace), shell=True, stdout=subprocess.PIPE)
        cmd.communicate()
        return cmd.returncode == 0

    @staticmethod
    def new_workspace(terraform_dir, workspace_name):
        old_path = os.getcwd()
        os.chdir(terraform_dir)

        cmd = subprocess.Popen("terraform workspace new {}".format(workspace_name), shell=True, stdout=subprocess.PIPE)
        cmd.communicate()

        os.chdir(old_path)
        return cmd.returncode == 0

    @staticmethod
    def workspaces(env, terraform_dir=None):
        old_path = os.getcwd()
        if terraform_dir:
            os.chdir(settings.terraform_env_dir(env))

        cmd = subprocess.Popen("terraform workspace list", shell=True, stdout=subprocess.PIPE)

        if terraform_dir:
            os.chdir(old_path)

        out = cmd.stdout.read().rstrip().decode("utf-8")

        workspaces = [x.strip(" *") for x in out.split("\n")]
        return [x for x in workspaces if x != "default"]

    class in_workspace:
        def __init__(self, terraform_dir, workspace_name):
            self.workspace_name = workspace_name
            self.terraform_dir = terraform_dir

        def __enter__(self):
            self.old_path = os.getcwd()
            os.chdir(self.terraform_dir)

            self.old_workspace = TerraformWorkspace.current_workspace()
            return TerraformWorkspace.select_workspace(self.workspace_name)

        def __exit__(self, etype, value, traceback):
            output = TerraformWorkspace.select_workspace(self.old_workspace)
            os.chdir(self.old_path)
            return output
