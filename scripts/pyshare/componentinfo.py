# coding=utf-8
import os
import yaml

import ndla_settings as settings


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
    def user_at_host(self):
        with open(os.path.join(settings.environments_path, settings.components_file), 'r') as stream:
            yml = yaml.load(stream)
            environment = yml.get(self.environment)
            return environment.get(self.component)

    @property
    def group(self):
        index_of_sep = self.component.find("/")
        index_of_sep = 0 if index_of_sep == -1 else index_of_sep + 1
        return self.component[:index_of_sep]

    @property
    def component(self):
        return self._component

    @property
    def component_without_group(self):
        return self.component.replace(self.group, "")

    def is_local_env(self):
        return self._environment == settings.local_environment

    def is_production_env(self):
        return self._environment == settings.production_environment

    def is_ndla_component(self):
        return self.group == "ndla/"

    def is_full_deployment(self):
        return self.docker_compose_file == self.all_compose_file

    def is_snapshot_tag(self):
        return self.tag == settings.snapshot_tag

    def is_latest_tag(self):
        return self.tag == settings.latest_tag

    def verify_for_deployment(self):
        if self.tag is None:
            raise RuntimeError("Tag None is not valid for deploy to {}".format(self.environment))

    @property
    def docker_compose_file(self):
        environment_dir = os.path.join(settings.environments_path, self._environment)
        return os.path.join(environment_dir, "{}.yml".format(self._component))

    @property
    def all_compose_file(self):
        environment_dir = os.path.join(settings.environments_path, self._environment)
        return os.path.join(environment_dir, "{}".format(settings.all_compose_filename))

    @property
    def docker_compose_file_name(self):
        return "{}.yml".format(self.component.replace(self.group, ""))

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
