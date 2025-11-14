from __future__ import annotations

import subprocess
from base64 import b64decode
from typing import Dict

import docker

from .. import ndla_settings as settings
from ..componentinfo import ComponentInfo
from ..ecr import ECR
from ..ndla_utils import (
    cd,
    get_all_local_components,
    info_message,
    milestone_message,
    run_local,
)


def component_tag_key(component_name: str) -> str:
    """Derive the environment variable name that stores the component tag."""
    return f"{component_name.upper().replace('-', '_')}_TAG"


def preload_k3d_image(component_info: ComponentInfo) -> None:
    """Preload the desired image into the k3d cluster to speed up deployment."""
    k3d_cluster_name = component_info.environment.removeprefix("k3d-")
    image_name = f"ndla/{component_info.component_name}:{component_info.tag}"
    info_message(
        f"Preloading image '{image_name}' into k3d cluster '{k3d_cluster_name}'"
    )

    subprocess.call(
        [
            "k3d",
            "image",
            "import",
            image_name,
            "--cluster",
            k3d_cluster_name,
        ]
    )


def build_snapshot_component(component_info: ComponentInfo) -> dict[str, str]:
    """Build a snapshot artifact and return the environment variable mapping."""
    with cd(component_info.build_directory):
        subprocess.call(component_info.build_command())

    tag_key = component_tag_key(component_info.component_name)
    return {tag_key: component_info.tag}


def pull_docker_image(image_name: str, tag: str) -> None:
    """Pull a docker image from ECR and re-tag it for local use."""
    cli = docker.from_env(version="auto")
    image = f"ndla/{image_name}:{tag}"
    repo_url = (
        f"{settings.aws_accounts['prod']}.dkr.ecr.eu-central-1.amazonaws.com/{image}"
    )

    with ECR() as ecr:
        auth_token = ecr.get_login_token()

    username, password = (
        b64decode(auth_token["authorizationToken"]).decode("utf-8").split(":")
    )
    auth_config = {
        "username": username,
        "password": password,
        "registry": auth_token["proxyEndpoint"],
    }

    info_message(f"Pulling docker image '{repo_url}'")
    info_message("This might take some time...")
    pulled_image = cli.images.pull(repo_url, auth_config=auth_config)

    pulled_image.tag(image)

    if pulled_image:
        milestone_message(f"Docker image '{repo_url}' pulled successfully...")


def fetch_and_load_component(component_info: ComponentInfo) -> dict[str, str]:
    """Fetch the correct docker image for a component and expose the tag."""
    if component_info.is_latest_tag():
        version = component_info.get_latest_release_key()
    else:
        version = component_info.tag

    pull_docker_image(component_info.component_name, version)

    tag_key = component_tag_key(component_info.component_name)
    return {tag_key: version}


def fetch_and_load_all_components() -> Dict[str, str]:
    """Load docker images for all default components."""
    component_tags: Dict[str, str] = {}
    all_components = [
        component_name
        for component_name in get_all_local_components()
        if component_name not in settings.custom_components
    ]
    for component in all_components:
        tag_key, tag = list(
            fetch_and_load_component(
                ComponentInfo(
                    settings.local_environment, component, settings.latest_tag
                )
            ).items()
        )[0]
        component_tags[tag_key] = tag
    return component_tags


def deploy_to_local_environment(component_info: ComponentInfo) -> None:
    """Deploy a component to the local docker-compose environment."""
    if component_info.is_full_deployment():
        env_vars = fetch_and_load_all_components()
        run_local(f"docker compose -f {component_info.all_compose_file} stop", env_vars)
        if run_local(
            f"docker compose -f {component_info.all_compose_file} up -d", env_vars
        ):
            milestone_message("Successfully deployed all components")
        return

    if component_info.is_ndla_component():
        if component_info.is_snapshot_tag():
            env_vars = build_snapshot_component(component_info)
        else:
            env_vars = fetch_and_load_component(component_info)
    else:
        env_vars = {}

    run_local(
        f"docker compose -f {component_info.all_compose_file} "
        f"stop {component_info.component_name}",
        env_vars,
    )
    up_return_code = run_local(
        f"docker compose -f {component_info.all_compose_file} up -d --no-deps "
        f"{component_info.component_name}",
        env_vars,
    )

    if up_return_code == 0:
        milestone_message(f"Successfully deployed {component_info}")
