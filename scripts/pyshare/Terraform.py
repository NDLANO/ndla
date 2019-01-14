import json
import subprocess
import os

from . import ndla_settings as settings
from .ndla_utils import cd


class TerraformOutput(object):
    env = None

    def __init__(self, env):
        self.env = env

    def _all(self):
        output_dict = {}
        with cd(os.path.join(settings.terraform_env_dir, self.env)):
            cmd = subprocess.Popen("terraform state pull", shell=True, stdout=subprocess.PIPE)
            state = json.load(cmd.stdout)

            for module in filter(self.is_root_module, state["modules"]):
                for output_key in module["outputs"].keys():
                    tf_path = "{path}.{key}".format(path=".".join(module["path"]), key=output_key)
                    output_dict[tf_path] = {
                        "module_name": module["path"][-1],
                        "value": module["outputs"].get(output_key, {}).get("value")
                    }

        return output_dict

    def get(self, variable):
        return self._all().get(variable)

    def databases(self):
        key = "root.{}.postgres_configs".format(self.env)
        return self._all().get(key, {}).get("value")

    def elasticsearch_endpoints(self):
        all = self._all()

        region_key = "root.{}.aws_region".format(self.env)
        es_key = "root.{}.elasticsearch_hostnames".format(self.env)

        return {
            "region": all[region_key]["value"],
            "endpoints": all.get(es_key, {}).get("value")
        }

    def endpoints(self): # FIX
        return {key.replace("-endpoint", ""): "http://{}".format(value) for key, value in list(self._all().items()) if
                "endpoint" in key and len(value) > 0}

    def grafana(self):
        return {key: value for key, value in list(self._all().items()) if "grafana_access" in key and len(value) > 0}

    @staticmethod
    def is_root_module(module):
        path = module["path"]
        return len(path) <= 3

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
    def workspaces(terraform_dir=None):
        old_path = os.getcwd()
        if terraform_dir:
            os.chdir(settings.terraform_env_dir)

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
