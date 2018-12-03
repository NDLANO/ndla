# coding=utf-8
import os

from . import ndla_settings as settings
from .ndla_utils import fail_with_message
from .s3 import S3


class ComponentInfo(object):
    def __init__(self, environment, component, tag):
        self._environment = environment
        self._component = component
        self._tag = tag

    @property
    def tag(self):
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
        return self.tag == settings.latest_tag

    def resolve_tag(self):
        if self.is_latest_tag():
            pass

    def get_latest_tag_for_component(self, environment):
        objects = S3(settings.s3_bucket_codedeploy_name, environment).list_objects(self.component_name)
        if not objects or len(objects) < 1:
            return None
        return objects[0]['Key']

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
