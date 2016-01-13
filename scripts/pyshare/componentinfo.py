# coding=utf-8
import os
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
                return settings.snapshot_tag

            elif not self.is_production_env():
                return settings.latest_tag

    @property
    def environment(self):
        return self._environment

    # TODO: Bytt ut med et oppslag til fil som holder rede på hvilken server hver komponent kjører på.
    @property
    def server(self):
        if self.environment == settings.production_environment:
            return "ubuntu@api-prod"
        if self.environment == settings.test_environment:
            return "ubuntu@api-test"
        if self.environment == settings.local_environment:
            return "localhost"

    @property
    def component(self):
        return self._component

    def is_local_env(self):
        return self._environment == settings.local_environment

    def is_production_env(self):
        return self._environment == settings.production_environment

    def is_ndla_component(self):
        return self._component.startswith("ndla/")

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
    def docker_compose_file_name(self):
        return "{}.yml".format(self.component.replace("ndla/", ""))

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
