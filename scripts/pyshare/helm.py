import os
import json
import shlex
from subprocess import Popen, PIPE
from .ndla_utils import confirm, info_message
from .ndla_settings import charts_path

class Helm:
    def __init__(self, env, verbose=False):
        self.env = env
        self.verbose = verbose

    def __build_command(self, args):
        cmd = "helm --kube-context {} {}".format(self.env, args)
        if self.verbose:
            print(cmd)
        return shlex.split(cmd)

    def upgrade(self, component, version):
        release = self.get_release(component)
        if len(release) > 1:
            raise Exception("Found multiple releases of component {}: {}".format(component, ", ".join(map(lambda x: x["Chart"], release))))
        if len(release) == 0:
            raise Exception("Could not find any releases of component {}".format(component))

        release = release[0]

        chart_path = os.path.join(charts_path, component)

        cmd = self.__build_command("upgrade --set environment={env} {release} {component}".format(env=self.env, release=release["Name"], component=chart_path))
        p = Popen(cmd)
        if p.wait() != 0:
            raise Exception("Failed to upgrade helm release")

    def install(self, component, version):
        release = self.get_release(component)
        if len(release) != 0:
            if not confirm("{} has already been deployed. Are you sure you want to install a new copy?".format(component)):
                info_message("Aborting install..")

        chart_path = os.path.join(charts_path, component)

        cmd = self.__build_command("install --set environment={} {}".format(self.env, chart_path))
        p = Popen(cmd)
        if p.wait() != 0:
            raise Exception("Failed to install helm release")

    def component_is_deployed(self, component):
        return len(self.get_release(component)) > 0

    def get_release(self, component_name):
        return [release for release in self.list() if component_name in release["Chart"]]

    def list(self):
        cmd = self.__build_command("list --output json")
        p = Popen(cmd, stdout=PIPE)

        if p.wait() != 0:
            raise Exception("Failed to list helm releases")

        return json.loads(p.stdout.read()).get("Releases", [])
