# coding=utf-8
import os

from . import ndla_settings as settings
from .s3 import S3
from .ecr import ECR

class ComponentInfo(object):
    def __init__(self, environment, component, tag):
        self._environment = environment
        self._component = component
        self._tag = tag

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
        return self._tag == settings.latest_tag

    def _get_latest_tag(self):
        return settings.latest_tag
        ecr = ECR()
        images = ecr.get_images("ndla/{}".format(self.component_name))
        images.sort(key=lambda x: x["imagePushedAt"], reverse=True)
        image = images[0] # first element should be latest after it was sorted
        tag = image.get("imageTags", ["?"])[0]

        return tag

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
