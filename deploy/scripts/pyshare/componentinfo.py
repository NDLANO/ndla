# coding=utf-8
import os

from . import ndla_settings as settings
from .ecr import ECR
from .onepassword.files import local_docker_config_file


# Releasable components that are contained in this repository or no repository at all
# Useful for cronjobs, external helm charts and other stuff that does not need its own repository.
class RepolessComponent:
    def __init__(
        self,
        name: str,
        dockerfile_path: str | None = None,
        build_context: str | None = None,
        namespace: str = "default",
        helm: bool = True,
    ):
        """get_deploy_options_function has to be a function which generates a list of options in a style of
        'a.key.we.want=thevaluewewant'. The function has to take exactly one argument (The environment name).
        """
        self.name = name
        self.dockerfile_path = dockerfile_path
        self.build_context = build_context
        self.namespace = namespace
        self.helm = helm

        if not self.dockerfile_path:
            self.should_build = False
        else:
            self.should_build = True


def get_repoless_component(name: str) -> RepolessComponent | None:
    return next((x for x in get_repoless_components() if x.name == name), None)


def get_repoless_components() -> list[RepolessComponent]:
    return [
        RepolessComponent(
            "cronjob-index-api",
            dockerfile_path=os.path.join(settings.config_path, "scripts", "index_api"),
        ),
        RepolessComponent(
            "cronjob-sitemap",
            dockerfile_path=os.path.join(settings.config_path, "scripts", "sitemap"),
            build_context=os.path.join(settings.ndla_deploy_path),
        ),
        RepolessComponent(
            "matomo",
            dockerfile_path=os.path.join(settings.config_path, "scripts", "matomo"),
            helm=False,
        ),
        RepolessComponent(
            "nodebb",
            dockerfile_path=os.path.join(settings.config_path, "scripts", "nodebb"),
            helm=False,
        ),
        RepolessComponent(
            "bookstack",
            dockerfile_path=os.path.join(settings.config_path, "scripts", "bookstack"),
            helm=False,
        ),
    ]


class ComponentInfo(object):
    def __init__(self, environment: str, component: str, tag: str | None):
        self._environment = environment
        self._component = component
        self._tag = tag
        self.repoless_component = get_repoless_component(component)

    @property
    def tag(self) -> str:
        if self._tag == settings.latest_tag:
            return self._get_latest_tag()

        if self._tag:
            return self._tag

        if self.is_local_env():
            if self.is_full_deployment():
                return self._get_latest_tag()
            return settings.snapshot_tag
        if not self.is_production_env():
            return self._get_latest_tag()

        return ""  # TODO: Is this okay?

    def __str__(self) -> str:
        return "{}:{}".format(self.component_name, self.tag)

    def is_helm_component(self) -> bool:
        if self.repoless_component:
            return self.repoless_component.helm
        return True

    @property
    def requested_tag(self) -> str | None:
        """Return the tag exactly as requested, before any resolution."""
        return self._tag

    @property
    def environment(self) -> str:
        return self._environment

    @property
    def component_name(self) -> str:
        return self._component

    @property
    def namespace(self) -> str:
        if self.repoless_component:
            return self.repoless_component.namespace
        return "default"

    def is_local_env(self) -> bool:
        return (
            self._environment == settings.local_environment
            or self._environment.startswith("k3d-")
        )

    def is_k3d_env(self) -> bool:
        return self._environment.startswith("k3d-")

    def is_docker_env(self) -> bool:
        return self._environment == settings.local_environment

    def is_production_env(self) -> bool:
        return self._environment == settings.production_environment

    def is_ndla_component(self) -> bool:
        return self.component_name not in settings.custom_components

    def is_backend_component(self) -> bool:
        return self.component_name in settings.ndla_backend_services

    def is_full_deployment(self) -> bool:
        return self.component_name == "all"

    def is_snapshot_tag(self) -> bool:
        return self.tag == settings.snapshot_tag

    def is_latest_tag(self) -> bool:
        return (self._tag or "latest") == settings.latest_tag

    def _get_latest_tag(self) -> str:
        if self.is_full_deployment():
            return "latest"

        return self.__get_latest_ecr_tag()

    def __get_latest_ecr_tag(self) -> str:
        with ECR() as ecr:
            return ecr.get_latest_component_tag(self.component_name)

    def get_latest_release_key(self) -> str:
        return self._get_latest_tag()

    def get_latest_tag(self) -> str:
        return self._get_latest_tag()

    def verify_for_deployment(self) -> None:
        if self.tag is None:
            raise RuntimeError(
                "Tag None is not valid for deploy to {}".format(self.environment)
            )

    @property
    def docker_compose_file(self) -> str:
        environment_dir = os.path.join(settings.environments_path, self._environment)
        return os.path.join(environment_dir, "{}.yml".format(self._component))

    @property
    def all_compose_file(self) -> str:
        return local_docker_config_file.decrypted_path

    @property
    def _component_directory(self) -> str:
        return self._component.replace("ndla/", "")

    @property
    def is_backend_monorepo(self) -> bool:
        return os.path.isdir(
            os.path.join(self.backend_monorepo_path, self._component_directory)
        )

    @property
    def backend_monorepo_path(self) -> str:
        if settings.monorepo_root:
            return os.path.join(settings.monorepo_root, "backend")
        return os.path.join(settings.ndla_home_path, "backend")

    @property
    def frontend_monorepo_component_path(self) -> str | None:
        """Path to a frontend component inside the monorepo, if it exists there."""
        if not settings.monorepo_root:
            return None
        path = os.path.join(
            settings.monorepo_root, "frontend", self._component_directory
        )
        return path if os.path.isdir(path) else None

    @property
    def bake_file(self) -> str | None:
        """The monorepo docker-bake.hcl that builds this component, if there is one."""
        if not settings.monorepo_root:
            return None
        if not (self.is_backend_monorepo or self.frontend_monorepo_component_path):
            return None
        path = os.path.join(settings.monorepo_root, "docker-bake.hcl")
        return path if os.path.isfile(path) else None

    @property
    def bake_target(self) -> str:
        return "backend" if self.is_backend_monorepo else self._component_directory

    def bake_variables(self, version: str) -> dict[str, str]:
        variables = {"COMPONENT_VERSION": version}
        if self.is_backend_monorepo:
            variables["MODULE"] = self._component_directory
        return variables

    def bake_command(
        self, *, tags: list[str], output: str, platforms: list[str] | None = None
    ) -> list[str]:
        """Bakes this component from the monorepo root. Platforms are set on every
        target, since the stages a target links in do not inherit its platform."""
        if not self.bake_file:
            raise RuntimeError("Component has no docker-bake.hcl")
        target = self.bake_target
        cmd = ["docker", "buildx", "bake", "-f", self.bake_file, target]
        for tag in tags:
            cmd += ["--set", f"{target}.tags={tag}"]
        if platforms:
            cmd += ["--set", f"*.platform={','.join(platforms)}"]
        cmd += ["--set", f"{target}.output={output}"]
        return cmd

    @property
    def build_directory(self) -> str:
        if self.is_backend_monorepo:
            return self.backend_monorepo_path

        frontend_path = self.frontend_monorepo_component_path
        if frontend_path:
            return frontend_path

        if self.repoless_component:
            return settings.ndla_deploy_path

        regular_component_path = os.path.join(
            settings.ndla_home_path, self._component_directory
        )
        return regular_component_path

    def build_command(self, args: list[str] | None = None) -> list[str]:
        if args is None:
            args = []

        if self.is_backend_monorepo:
            cmd = [
                os.path.join(self.backend_monorepo_path, "build.sh"),
                self._component_directory,
            ]
            return cmd + args

        shell_build = os.path.join(self.build_directory, "build.sh")
        if os.path.exists(shell_build):
            return [shell_build] + args
        else:
            raise RuntimeError("Component has no build.sh")
