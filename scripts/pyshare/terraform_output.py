import json
import subprocess

from ndla_utils import cd


class TerraformOutput(object):
    state_file_path = None

    def __init__(self, state_file_path):
        self.state_file_path = state_file_path

    def all(self):
        with cd(self.state_file_path):
            cmd = subprocess.Popen("terraform state pull", shell=True, stdout=subprocess.PIPE)
            state = json.load(cmd.stdout)

        output_dict = {}
        output_list = map(self.outputs_from_module, filter(self.is_root_module, state["modules"]))
        root_outputs = output_list[0] if len(output_list) == 1 else {}

        for key in root_outputs.keys():
            output_dict[key] = root_outputs.get(key).get("value")

        return output_dict

    def get(self, variable):
        return self.all().get(variable)

    def databases(self):
        return {key: value for key, value in self.all().items() if "postgres" in key}

    def endpoints(self):
        return {key.replace("-endpoint", ""): "http://{}".format(value) for key, value in self.all().items() if "endpoint" in key}

    def grafana(self):
        return {key: value for key, value in self.all().items() if "grafana_access" in key}

    @staticmethod
    def is_root_module(module):
        path = module["path"]
        return len(path) == 1 and path[0] == "root"

    @staticmethod
    def outputs_from_module(x):
        return x["outputs"]
