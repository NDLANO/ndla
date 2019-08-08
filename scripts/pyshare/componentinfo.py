# coding=utf-8
import os
import re

from . import ndla_settings as settings
from .s3 import S3
from .ecr import ECR
from .helm import Helm
from .Terraform import TerraformOutput
from .kubectl import Kubectl


# Releasable components that are contained in this repository or no repository at all
# Useful for cronjobs, external helm charts and other stuff that does not need its own repository.
class RepolessComponent:
    def __init__(self, name, dockerfile_path=None, build_context=None, get_deploy_options_function=None,
                 namespace="default", pre_deploy_function=None):
        """get_deploy_options_function has to be a function which generates a list of options in a style of
           'a.key.we.want=thevaluewewant'. The function has to take exactly one argument (The environment name)."""
        self.name = name
        self.dockerfile_path = dockerfile_path
        self.build_context = build_context
        self.options_func = get_deploy_options_function
        self.namespace = namespace
        self.pre_deploy_function = pre_deploy_function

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


def get_repoless_component(name):
    return next(filter(lambda x: x.name == name, get_repoless_components()), None)


def cert_manager_pre_deploy(environment):
    # cert-manager needs a few manual changes before deployment
    # https://docs.cert-manager.io/en/latest/getting-started/install/kubernetes.html
    ctl = Kubectl(environment)
    ctl.execute_raw("apply -f https://raw.githubusercontent.com/jetstack/cert-manager/release-0.8/deploy/manifests/00-crds.yaml")

    # Create cert-manager namespace
    ctl.apply({
        "apiVersion": "v1",
        "kind": "Namespace",
        "metadata": {
            "labels": { "certmanager.k8s.io/disable-validation": "true" },
            "name": "cert-manager"
        }
    })


def get_repoless_components():
    return [
    RepolessComponent("cronjob-index-search-api", dockerfile_path=os.path.join(settings.config_path, "terraform", "scripts", "index_searchapi")),
    RepolessComponent("cronjob-publish-articles", dockerfile_path=os.path.join(settings.config_path, "terraform", "scripts", "publish_articles")),
    RepolessComponent("cronjob-sitemap", dockerfile_path=os.path.join(settings.config_path, "terraform", "scripts", "sitemap"), build_context=os.path.join(settings.ndla_deploy_path)),
    RepolessComponent("cluster-autoscaler", namespace="kube-system", get_deploy_options_function=lambda env: {'cluster-autoscaler': {'autoDiscovery': {'clusterName': TerraformOutput(env).get("cluster_name")}}}),
    RepolessComponent("ndla-spot-termination-handler", namespace="kube-system"),
    RepolessComponent("prometheus-adapter"),
    RepolessComponent("ndla-cert-manager", namespace="cert-manager", pre_deploy_function=cert_manager_pre_deploy),
    RepolessComponent("ndla-fluentd-cloudwatch"),
    RepolessComponent("ndla-metrics-server"),
    RepolessComponent("ndla-ingress"),
    RepolessComponent("linkerd-dashboard-ingress", namespace="linkerd")
]


class ComponentInfo(object):
    def __init__(self, environment, component, tag):
        self._environment = environment
        self._component = component
        self._tag = tag
        self.repoless_component = get_repoless_component(component)

    @property
    def tag(self):
        def old_tag(self):
            if self._tag is not None:
                return self._tag
            else:
                if self.is_local_env():
                    if self.is_full_deployment():
                        return settings.latest_tag
                    else:
                        return settings.snapshot_tag

                elif not self.is_production_env():
                    return settings.latest_tag

        def new_tag(self):
            if self._tag:
                return self._tag if self._tag != settings.latest_tag else self._get_latest_tag()

            if self.repoless_component:
                return self._get_latest_tag_helm()

            if self.is_local_env():
                if self.is_full_deployment():
                    return self._get_latest_tag()
                else:
                    return settings.snapshot_tag

            elif not self.is_production_env():
                return self._get_latest_tag()

        if settings.env_is_k8s_enabled(self.environment):
            return new_tag(self)
        else:
            return old_tag(self)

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
        return self.component_name not in ["postgres", "search-engine"]

    def is_full_deployment(self):
        return self.component_name == "all"

    def is_snapshot_tag(self):
        return self.tag == settings.snapshot_tag

    def is_latest_tag(self):
        return (self._tag or "latest") == settings.latest_tag

    def _get_latest_tag(self):
        ecr = ECR()
        images = ecr.get_images("ndla/{}".format(self.component_name))
        images.sort(key=lambda x: x["imagePushedAt"], reverse=True)
        image = images[0]  # first element should be latest after it was sorted
        tag = image.get("imageTags", ["?"])[0]

        return tag

    def _get_latest_tag_helm(self):
        releases = Helm(self._environment).list_releases(self.component_name)
        return releases[0]['app_version']

    def get_latest_release_key(self):
        def old_get_latest_release_key(self):
            objects = S3(settings.s3_bucket_codedeploy_name, self._environment).list_objects(self.component_name)
            if not objects or len(objects) < 1:
                return None
            return objects[0]['Key']

        def new_get_latest_release_key(self):
            return self._get_latest_tag()

        if settings.env_is_k8s_enabled(self.environment):
            return new_get_latest_release_key(self)
        else:
            return old_get_latest_release_key(self)

    def get_latest_tag(self):
        def old_get_latest_tag(self):
            objects = S3(settings.s3_bucket_codedeploy_name, self._environment).list_objects(self.component_name)
            if not objects or len(objects) < 1:
                return None
            key = objects[0]['Key']
            tag = re.sub(f'{self.component_name}/', '', key)
            tag = re.sub('.zip', '', tag)
            return tag

        def new_get_latest_tag(self):
            return self._get_latest_tag()

        if settings.env_is_k8s_enabled(self.environment):
            return new_get_latest_tag(self)
        else:
            return old_get_latest_tag(self)

    def verify_for_deployment(self):
        if self.tag is None:
            raise RuntimeError("Tag None is not valid for deploy to {}".format(self.environment))

    @property
    def docker_compose_file(self):
        environment_dir = os.path.join(settings.environments_path, self._environment)
        return os.path.join(environment_dir, "{}.yml".format(self._component))

    @property
    def all_compose_file(self):
        return settings.local_docker_config_file

    @property
    def build_directory(self):
        return os.path.join(settings.ndla_home_path, self._component.replace("ndla/", ""))

    @property
    def build_command(self):
        shell_build = os.path.join(self.build_directory, "build.sh")
        if os.path.exists(shell_build):
            return shell_build
        else:
            raise RuntimeError("Component has no build.sh")
