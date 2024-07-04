from __future__ import annotations
import json
import os
import shlex
from subprocess import Popen, PIPE
from typing import TypedDict, cast, List, TYPE_CHECKING, Any
from typing_extensions import NotRequired

import requests
from requests.auth import HTTPBasicAuth
from ruamel import yaml

from .kubectl import get_config_env
from .ndla_settings import (
    charts_path,
    chart_repo_name,
    local_environment,
    chart_museum_url,
    secrets_path,
)
from .ndla_utils import (
    confirm,
    error_message,
    warning_message,
    info_message,
    milestone_message,
    cd,
    fail_with_message,
)

if TYPE_CHECKING:
    from .componentinfo import ComponentInfo

ReleaseDict = TypedDict(
    "ReleaseDict",
    {
        "name": str,
        "chart": NotRequired[str],
        "chart_version": str,
        "app_version": str,
        "description": str,
    },
)


def _generate_component_option_string(component_info: ComponentInfo) -> str:
    if component_info.repoless_component:
        component_options: list[str] = []
        set_opts = " ".join(list(map(lambda opt: f"--set {opt}", component_options)))
        return f"--namespace {component_info.repoless_component.namespace} {set_opts}"
    else:
        return ""


def get_branch_from_chart(chart: dict[Any, Any] | None) -> str:
    if not chart:
        return "unknown"

    for keyword in chart.get("keywords", []):
        if keyword.startswith("branch="):
            return cast(str, keyword.split("=")[-1])
    else:
        return "master"


def get_branch_of_component(component: str, version: str) -> str:
    charts = get_all_charts_for_component(component)
    chart = charts.get(version)
    return get_branch_from_chart(chart)


def get_all_charts_for_component(component: str) -> dict[Any, Any]:
    repo_info = get_required_repositories()[0]
    index_resp = requests.get(
        f"{repo_info.url}/api/charts/{component}",
        auth=HTTPBasicAuth(
            cast(str, repo_info.username), cast(str, repo_info.password)
        ),
    )
    if index_resp.status_code != 200:
        warning_message("Fetching helm index failed, branches will not be included...")

    return {chart.get("appVersion"): chart for chart in index_resp.json() or []}


class HelmRepositoryInfo:
    def __init__(
        self,
        name: str,
        url: str,
        description: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ):
        self.name = name
        self.url = url
        self.username = username
        self.password = password
        self.description = description

    def __repr__(self) -> str:
        return f"{self.name} - {self.url}"


def get_required_repositories() -> list[HelmRepositoryInfo]:
    chart_museum_secret_path = os.path.join(
        secrets_path, "ndla-chartmuseum.secrets.yml"
    )
    with open(chart_museum_secret_path) as secret:
        chart_museum_secrets = yaml.safe_load(secret)
        cm_user = chart_museum_secrets["test"]["BASIC_AUTH_USERNAME"]
        cm_pass = chart_museum_secrets["test"]["BASIC_AUTH_PASSWORD"]
    return [
        HelmRepositoryInfo(
            chart_repo_name,
            chart_museum_url,
            description="Repository for NDLA charts.",
            username=cm_user,
            password=cm_pass,
        ),
        HelmRepositoryInfo(
            "stable",
            "https://charts.helm.sh/stable",
            description="Default chart repository.",
        ),
        HelmRepositoryInfo(
            "jetstack",
            "https://charts.jetstack.io",
            description="Used for ndla-cert-manager dependency.",
        ),
        HelmRepositoryInfo(
            "incubator",
            "https://charts.helm.sh/incubator",
            description="Used for fluentd-cloudwatch",
        ),
    ]


class Helm:
    def __init__(self, env: str, verbose: bool = False):
        self.env = env
        self.verbose = verbose
        self.add_repositories_if_missing(True)

    def _execute_command(
        self, cmd: list[str], hide_output: bool = True
    ) -> Popen[bytes]:
        out = PIPE if hide_output else None
        p = Popen(cmd, stdout=out, env=get_config_env(self.env))
        return p

    def __get_repo_dict(self) -> dict[str, str]:
        cmd = self.__build_command("repo list")
        p = self._execute_command(cmd)
        code = p.wait()
        if code == 1:
            return {}
        if code != 0 or p.stdout is None:
            raise Exception("Failed to get repositories")

        output = str(p.stdout.read(), "utf-8")
        repos = {}

        for line in output.splitlines()[1:]:
            repo_name, repo_url = [x.strip() for x in line.split("\t")]
            repos[repo_name] = repo_url

        return repos

    def purge_release_name(self, release_name: str) -> bool:
        cmd = self.__build_command(f"delete --purge {release_name}")

        p = self._execute_command(cmd, hide_output=False)
        if p.wait() != 0:
            return False
        return True

    def get_plugin_list(self) -> dict[str, str]:
        cmd = self.__build_command("plugin list")
        p = self._execute_command(cmd)
        p.wait()

        if p.stdout is None:
            raise Exception("Failed to get helm plugins")

        output = str(p.stdout.read(), "utf-8")
        plugins = {}

        for line in output.splitlines()[1:]:
            plugin_name, plugin_version, _ = [x.strip() for x in line.split("\t")]
            plugins[plugin_name] = plugin_version

        return plugins

    def add_push_plugin_if_missing(self) -> bool:
        required_push_plugin_version = "0.10.1"

        plugins = self.get_plugin_list()
        push_plugin_version = plugins.get("cm-push")
        if not push_plugin_version:
            info_message("Helm cm-push plugin not installed, attempting install...")
            cmd = self.__build_command(
                f"plugin install https://github.com/chartmuseum/helm-push --version {required_push_plugin_version}"
            )
            p = self._execute_command(cmd, hide_output=False)
            code = p.wait()

            if code == 0:
                milestone_message("Helm cm-push plugin installed!")
                return True

            error_message(
                "Something went wrong when installing helm push plugin, see output."
            )
            return False

        if push_plugin_version != required_push_plugin_version:
            error_message(
                "Wrong version installed, but we are too scared to do something about it."
            )
            error_message(
                "If you feel safe, delete the plugin with `helm plugin remove cm-push` and try again."
            )
            return False

        return True

    def add_repositories_if_missing(self, quiet: bool = False) -> None:
        if self.env == local_environment:
            return
        installed_repos = self.__get_repo_dict()
        missing_repositories = [
            repo
            for repo in get_required_repositories()
            if repo.name not in installed_repos
        ]

        if len(missing_repositories) > 0:
            if not quiet:
                warning_message(
                    "Helm repositories '{}' are missing.".format(
                        ", ".join([repo.name for repo in missing_repositories])
                    )
                )
                if not confirm(
                    "Would you like this script to attempt to install missing repositories?",
                    default=True,
                ):
                    return

            for repo in missing_repositories:
                info_message(
                    f"Adding repository '{repo.name}' with url '{repo.url}' {repo.description}"
                )

                cmdargs = f"repo add {repo.name} {repo.url}"
                if repo.username and repo.password:
                    cmdargs += f" --username {repo.username} --password {repo.password}"
                cmd = self.__build_command(cmdargs)

                p = self._execute_command(cmd)
                if p.wait() != 0:
                    error_message(
                        f"Failed adding '{repo.name}' repository. See previous output."
                    )
                else:
                    milestone_message(f"Successfully added '{repo.name}' repository.")

    def __build_command(self, args: str) -> list[str]:
        cmd = f"helm --kube-context {self.env} {args}"
        if self.verbose:
            info_message(cmd)
        return shlex.split(cmd)

    def upgrade(
        self,
        component_info: ComponentInfo,
        version: str,
        values: dict[str, str] | None = None,
        timeout: str = "5m0s",
    ) -> None:
        component_name = component_info.component_name
        releases = self.get_release(component_name)
        if len(releases) > 1:
            release_str = ", ".join(map(lambda x: x["chart"], releases))
            raise Exception(
                f"Found multiple releases of component {component_name}: {release_str}"
            )
        if len(releases) == 0:
            raise Exception(
                f"Could not find any releases of component {component_name}"
            )

        release = releases[0]

        component_option_str = _generate_component_option_string(component_info)

        values_str = " ".join([f"--set {k}={v}" for k, v in (values or {}).items()])

        cmd = self.__build_command(
            f"upgrade "
            f"--atomic --timeout {timeout} "
            f"--set env={self.env} {component_option_str} {release['name']} "
            f"{values_str} "
            f"{chart_repo_name}/{component_name} --version {version} "
        )

        info_message(
            f"Running atomic upgrade, upgrade will fail and rollback if not successful after {timeout}..."
        )

        p = self._execute_command(cmd, hide_output=False)
        if p.wait() != 0:
            fail_with_message("Failed to upgrade helm release")

    def install(
        self,
        component_info: ComponentInfo,
        version: str,
        name: str | None = None,
        values: dict[str, str] | None = None,
        timeout: str = "5m0s",
    ) -> None:
        component_name = component_info.component_name
        release = self.get_release(component_name)
        if len(release) != 0:
            if name:
                num = {"1": "st", "2": "nd", "3": "rd"}
                suffix = num.get(str(len(release))[-1], "th")
                info_message(
                    f"Installing {len(release)}{suffix} release of {component_info.component_name} because name ({name}) was supplied..."
                )
            elif not confirm(
                f"{component_name} has already been deployed. Are you sure you want to install a new copy?"
            ):
                info_message("Aborting install..")

        component_option_str = _generate_component_option_string(component_info)

        if not name:
            name = "--generate-name"

        values_str = " ".join([f"--set {k}={v}" for k, v in (values or {}).items()])

        cmd = self.__build_command(
            f"install "
            f"--atomic --timeout {timeout} "
            f"--set env={self.env} {component_option_str} "
            f"{values_str} "
            f"{name} "
            f"{chart_repo_name}/{component_name} --version {version}"
        )

        info_message(
            f"Running atomic install, install will fail and be purged if not successful after {timeout}..."
        )

        p = self._execute_command(cmd, hide_output=False)
        if p.wait() != 0:
            fail_with_message("Failed to install helm release")

    def uninstall(self, release_name: str) -> None:
        cmd = self.__build_command(f"uninstall {release_name}")

        info_message(f"Removing helm release '{release_name}'...")

        p = self._execute_command(cmd, hide_output=False)
        if p.wait() != 0:
            fail_with_message(f"Failed to uninstall helm release '{release_name}'")

    def push(self, chart_name: str) -> None:
        with cd(charts_path):
            cmd = self.__build_command(f"cm-push {chart_name} {chart_repo_name}")
            p = self._execute_command(cmd, hide_output=False)
            if p.wait() != 0:
                raise Exception("Failed to push helm chart!")

    def repo_update(self, hide_output: bool = True) -> None:
        cmd = self.__build_command("repo update")
        p = self._execute_command(cmd, hide_output=hide_output)
        if p.wait() != 0:
            raise Exception("Failed to push helm chart!")

    def component_is_deployed(self, component: str) -> bool:
        return len(self.get_release(component)) > 0

    def get_release(self, component_name: str) -> list[dict[str, str]]:
        return [
            release
            for release in self.list()
            if component_name == release["chart"].rsplit("-", 1)[0]
        ]

    def list(self) -> list[dict[str, str]]:
        cmd = self.__build_command("list -aA --output json")
        p = self._execute_command(cmd)

        if p.wait() != 0 or p.stdout is None:
            raise Exception("Failed to list helm releases")

        json_string = p.stdout.read() or "[]"
        charts = json.loads(json_string)
        charts.sort(key=lambda e: e["chart"])
        return cast(list[dict[str, str]], charts)

    def list_releases(self, component_name: str) -> List[ReleaseDict]:
        self.repo_update()
        cmd = self.__build_command(f"search repo {chart_repo_name}/{component_name} -l")
        p = self._execute_command(cmd)
        outs, errs = p.communicate(timeout=15)
        if p.wait() != 0:
            raise Exception(f"Failed to list releases for {component_name}: {cmd}")

        lines = outs.splitlines()[1:]
        versions: List[ReleaseDict] = []
        for line_bytes in lines:
            line = line_bytes.decode("utf-8").split("\t")
            d: ReleaseDict = {
                "name": line[0].strip(),
                "chart_version": line[1].strip(),
                "app_version": line[2].strip(),
                "description": line[3].strip(),
            }
            versions.append(d)
        return versions

    def get_all_latest(self) -> dict[str, ReleaseDict]:
        self.repo_update()
        cmd = self.__build_command(f"search repo {chart_repo_name}/")
        p = self._execute_command(cmd)
        if p.wait() != 0 or p.stdout is None:
            raise Exception(f"Failed to list latest releases: {cmd}")

        lines = p.stdout.read().splitlines()[1:]
        components: dict[str, ReleaseDict] = {}
        for line_bytes in lines:
            line = line_bytes.decode("utf-8").split("\t")
            component_name = line[0].split("/")[-1].strip()
            chart_version = line[1].strip()
            app_version = line[2].strip()
            description = line[3].strip()

            components[component_name] = {
                "name": component_name,
                "chart": f"{component_name}-{chart_version}",
                "chart_version": chart_version,
                "app_version": app_version,
                "description": description,
            }
        return components

    def get_values(self, component_name: str) -> str:
        release_name = self.get_release(component_name)[0]["name"]
        cmd = self.__build_command(f"get all {release_name}")
        p = self._execute_command(cmd)
        if p.wait() != 0 or p.stdout is None:
            raise Exception(f"Failed to get values for {release_name}: {cmd}")
        values = p.stdout.read().decode("utf-8")
        return values

    def create_temp_template(self, env: str, component_name: str) -> str:
        if component_name == "cronjob-index-api":
            cmd = self.__build_command(
                f"template {charts_path}/{component_name} --set env={env} --set ApiHostVariable='ARTICLE_API_HOST' --set ComponentName={'article-api'} "
                ### Dette trengs fordi cronjob-index-api trenger å vite hvilken api den skal bruke for å mocke data. Alternativt kan dette hentes fra tf.state
            )
        else:
            cmd = self.__build_command(
                f"template {charts_path}/{component_name} --set env={env} "
            )
        p = self._execute_command(cmd)
        if p.wait() != 0 or p.stdout is None:
            raise Exception(f"Failed to create template for {component_name}: {cmd}")
        return p.stdout.read().decode("utf-8")
