import os
import json
import shlex
from subprocess import Popen, PIPE
from .ndla_utils import confirm, info_message, cd
from .ndla_settings import charts_path, chart_repo_name


def _generate_component_option_string(component_info):
        if component_info.repoless_component:
            component_options = component_info.repoless_component.options_as_keys(component_info.environment)
            return " ".join(list(map(lambda opt: f"--set {opt}", component_options)))
        else:
            return ""


class Helm:
    def __init__(self, env, verbose=False):
        self.env = env
        self.verbose = verbose

    def __build_command(self, args):
        cmd = f"helm --kube-context {self.env} {args}"
        if self.verbose:
            info_message(cmd)
        return shlex.split(cmd)

    def upgrade(self, component_info, version):
        component_name = component_info.component_name
        release = self.get_release(component_name)
        if len(release) > 1:
            releases = ", ".join(map(lambda x: x["Chart"], release))
            raise Exception(f"Found multiple releases of component {component_name}: {releases}")
        if len(release) == 0:
            raise Exception(f"Could not find any releases of component {component_name}")

        release = release[0]

        component_option_str = _generate_component_option_string(component_info)

        cmd = self.__build_command(f"upgrade "
                                   f"--set env={self.env} {component_option_str} {release['Name']} "
                                   f"{chart_repo_name}/{component_name} --version {version}")

        p = Popen(cmd)
        if p.wait() != 0:
            raise Exception("Failed to upgrade helm release")

    def install(self, component_info, version):
        component_name = component_info.component_name
        release = self.get_release(component_name)
        if len(release) != 0:
            if not confirm(f"{component_name} has already been deployed. Are you sure you want to install a new copy?"):
                info_message("Aborting install..")

        component_option_str = _generate_component_option_string(component_info)

        cmd = self.__build_command(f"install --set env={self.env} {component_option_str} "
                                   f"{chart_repo_name}/{component_name} --version {version}")
        p = Popen(cmd)
        if p.wait() != 0:
            raise Exception("Failed to install helm release")

    def push(self, chart_name):
        with cd(charts_path):
            cmd = self.__build_command(f"push {chart_name} {chart_repo_name}")
            p = Popen(cmd)
            if p.wait() != 0:
                raise Exception("Failed to push helm chart!")

    def repo_update(self):
        cmd = self.__build_command("repo update")
        p = Popen(cmd)
        if p.wait() != 0:
            raise Exception("Failed to push helm chart!")

    def component_is_deployed(self, component):
        return len(self.get_release(component)) > 0

    def get_release(self, component_name):
        return [release for release in self.list() if component_name == release["Chart"].rsplit('-', 1)[0]]

    def list(self):
        cmd = self.__build_command("list --output json")
        p = Popen(cmd, stdout=PIPE)

        if p.wait() != 0:
            raise Exception("Failed to list helm releases")

        json_string = p.stdout.read() or "{}"
        return json.loads(json_string).get("Releases", [])

    def list_releases(self, component_name):
        cmd = self.__build_command(f"search {chart_repo_name}/{component_name} -l")
        p = Popen(cmd, stdout=PIPE)
        if p.wait() != 0:
            raise Exception(f"Failed to list releases for {component_name}: {cmd}")

        lines = p.stdout.read().splitlines()[1:]
        versions = []
        for line in lines:
            line = line.decode("utf-8").split("\t")
            versions.append({
                "name": line[0].strip(),
                "chart_version": line[1].strip(),
                "app_version": line[2].strip(),
                "description": line[3].strip()
            })
        return versions
