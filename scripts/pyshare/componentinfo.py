# coding=utf-8
import os
import re

from . import ndla_settings as settings
from .ApiClients.ChartMuseum import ChartMuseum
from .s3 import S3
from .ecr import ECR
from .helm import Helm
from .Terraform import TerraformOutput
from .kubectl import Kubectl
from .Secrets import Secrets
from typing import Optional, List


# Releasable components that are contained in this repository or no repository at all
# Useful for cronjobs, external helm charts and other stuff that does not need its own repository.
class RepolessComponent:
    def __init__(
        self,
        name,
        dockerfile_path=None,
        build_context=None,
        get_deploy_options_function=None,
        namespace="default",
        pre_deploy_function=None,
        helm=True,
    ):
        """get_deploy_options_function has to be a function which generates a list of options in a style of
        'a.key.we.want=thevaluewewant'. The function has to take exactly one argument (The environment name).
        """
        self.name = name
        self.dockerfile_path = dockerfile_path
        self.build_context = build_context
        self.options_func = get_deploy_options_function
        self.namespace = namespace
        self.pre_deploy_function = pre_deploy_function
        self.helm = helm

        if not self.dockerfile_path:
            self.should_build = False
        else:
            self.should_build = True

    @staticmethod
    def _get_keys(val, old=""):
        l = []
        if isinstance(val, dict):
            for k in val.keys():
                l.extend(RepolessComponent._get_keys(val[k], old + "." + str(k)))
        elif isinstance(val, list):
            for i, k in enumerate(val):
                l.extend(RepolessComponent._get_keys(k, old + "." + str(i)))
        else:
            l.append("{}={}".format(old, str(val)))
        return l

    def options_as_keys(self, env):
        if self.options_func:
            options = self.options_func(env)
            return list(map(lambda key: key[1:], RepolessComponent._get_keys(options)))
        else:
            return []


def get_repoless_component(name: str) -> Optional[RepolessComponent]:
    return next(filter(lambda x: x.name == name, get_repoless_components()), None)


def get_repoless_components():
    return [
        RepolessComponent(
            "cronjob-index-api",
            dockerfile_path=os.path.join(
                settings.config_path, "terraform", "scripts", "index_api"
            ),
        ),
        RepolessComponent(
            "cronjob-sitemap",
            dockerfile_path=os.path.join(
                settings.config_path, "terraform", "scripts", "sitemap"
            ),
            build_context=os.path.join(settings.ndla_deploy_path),
        ),
        RepolessComponent("ndla-cert-manager", namespace="cert-manager"),
        RepolessComponent("ndla-ingress"),
        RepolessComponent("linkerd-dashboard-ingress", namespace="linkerd"),
        RepolessComponent(
            "matomo",
            dockerfile_path=os.path.join(
                settings.config_path, "terraform", "scripts", "matomo"
            ),
            helm=False,
        ),
        RepolessComponent(
            "nodebb",
            dockerfile_path=os.path.join(
                settings.config_path, "terraform", "scripts", "nodebb"
            ),
            helm=False,
        ),
        RepolessComponent(
            "bookstack",
            dockerfile_path=os.path.join(
                settings.config_path, "terraform", "scripts", "bookstack"
            ),
            helm=False,
        ),
    ]


class ComponentInfo(object):
    def __init__(self, environment, component, tag):
        self._environment = environment
        self._component = component
        self._tag = tag
        self.repoless_component = get_repoless_component(component)

    @property
    def tag(self):
        if self._tag:
            return (
                self._tag
                if self._tag != settings.latest_tag
                else self._get_latest_tag()
            )

        if self.is_local_env():
            if self.is_full_deployment():
                return self._get_latest_tag()
            else:
                return settings.snapshot_tag

        elif not self.is_production_env():
            return self._get_latest_tag()

    def __str__(self):
        return "{}:{}".format(self.component_name, self.tag)

    def is_helm_component(self):
        if self.repoless_component:
            return self.repoless_component.helm
        return True

    @property
    def environment(self):
        return self._environment

    @property
    def component_name(self):
        return self._component

    def is_local_env(self):
        return self._environment == settings.local_environment

    def is_production_env(self):
        return self._environment == settings.production_environment

    def is_ndla_component(self):
        return self.component_name not in settings.custom_components

    def is_backend_component(self):
        return self.component_name in settings.ndla_backend_services

    def is_full_deployment(self):
        return self.component_name == "all"

    def is_snapshot_tag(self):
        return self.tag == settings.snapshot_tag

    def is_latest_tag(self):
        return (self._tag or "latest") == settings.latest_tag

    def _get_latest_tag(self):
        if self.is_full_deployment():
            return "latest"
        if self.repoless_component:
            return self._get_latest_tag_helm()

        latest_chart = ChartMuseum().get_latest_master_chart(self.component_name)
        if latest_chart:
            return latest_chart["appVersion"]
        return self.__get_latest_ecr_tag()

    def __get_latest_ecr_tag(self):
        ecr = ECR()
        images = ecr.get_images("ndla/{}".format(self.component_name))
        images.sort(key=lambda x: x["imagePushedAt"], reverse=True)
        image = images[0]  # first element should be latest after it was sorted
        tag = image.get("imageTags", ["?"])[0]
        return tag

    def _get_latest_tag_helm(self):
        releases = Helm(self._environment).list_releases(self.component_name)
        return releases[0]["app_version"]

    def get_latest_release_key(self):
        return self._get_latest_tag()

    def get_latest_tag(self):
        return self._get_latest_tag()

    def verify_for_deployment(self):
        if self.tag is None:
            raise RuntimeError(
                "Tag None is not valid for deploy to {}".format(self.environment)
            )

    @property
    def docker_compose_file(self):
        environment_dir = os.path.join(settings.environments_path, self._environment)
        return os.path.join(environment_dir, "{}.yml".format(self._component))

    @property
    def all_compose_file(self):
        return settings.local_docker_config_file

    @property
    def is_backend_monorepo(self):
        component_directory = self._component.replace("ndla/", "")
        return os.path.exists(
            os.path.join(self.backend_monorepo_path, component_directory)
        )

    @property
    def backend_monorepo_path(self):
        monorepo_path = os.path.join(settings.ndla_home_path, "backend")
        return os.path.join(monorepo_path)

    @property
    def build_directory(self):
        if self.is_backend_monorepo:
            return self.backend_monorepo_path

        if self.repoless_component:
            return settings.ndla_deploy_path

        component_directory = self._component.replace("ndla/", "")
        regular_component_path = os.path.join(
            settings.ndla_home_path, component_directory
        )
        return regular_component_path

    def build_command(self, args: Optional[List[str]] = None):
        if args is None:
            args = []

        if self.is_backend_monorepo:
            cmd = [
                os.path.join(self.backend_monorepo_path, "build.sh"),
                self.component_name.replace("ndla/", ""),
            ]
            return cmd + args

        shell_build = os.path.join(self.build_directory, "build.sh")
        if os.path.exists(shell_build):
            return [shell_build] + args
        else:
            raise RuntimeError("Component has no build.sh")
