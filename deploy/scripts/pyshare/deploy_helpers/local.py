from __future__ import annotations

import json
import os
import subprocess
import tempfile
from base64 import b64decode
from typing import Callable, Dict, Any, cast

import docker
from docker import DockerClient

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


def preload_k3d_image(
    full_image_tag: str | None, component_info: ComponentInfo
) -> None:
    """Preload the desired image into the k3d cluster to speed up deployment."""
    k3d_cluster_name = component_info.environment.removeprefix("k3d-")
    if full_image_tag:
        image_name = full_image_tag
    else:
        image_name = f"ndla/{component_info.component_name}:{component_info.tag}"

    info_message(
        f"Preloading image '{image_name}' into k3d cluster '{k3d_cluster_name}'"
    )

    import_image_into_k3d(image_name, k3d_cluster_name)


def import_image_into_k3d(image_name: str, cluster_name: str) -> None:
    """Import a local Docker image into a k3d cluster.

    With Docker's containerd image store, images built by buildx are saved as an
    OCI index with attestation manifests, which `k3d image import <name>` fails
    to stream into the cluster. Exporting a single-platform tarball first avoids
    that.
    """
    platform = subprocess.run(
        [
            "docker",
            "image",
            "inspect",
            image_name,
            "--format",
            "{{.Os}}/{{.Architecture}}",
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    with tempfile.TemporaryDirectory() as tmpdir:
        tarball = os.path.join(tmpdir, "image.tar")
        subprocess.run(
            ["docker", "save", "--platform", platform, image_name, "-o", tarball],
            check=True,
        )
        subprocess.run(
            ["k3d", "image", "import", tarball, "--cluster", cluster_name],
            check=True,
        )


def build_snapshot_component(component_info: ComponentInfo) -> dict[str, str]:
    """Build a snapshot artifact and return the environment variable mapping."""
    if component_info.bake_file:
        subprocess.call(
            component_info.bake_command(
                tags=[f"ndla/{component_info.component_name}:{settings.snapshot_tag}"],
                output="type=docker",
            ),
            cwd=settings.monorepo_root,
            env={
                **os.environ,
                **component_info.bake_variables(settings.snapshot_tag),
            },
        )
    else:
        with cd(component_info.build_directory):
            subprocess.call(component_info.build_command())

    tag_key = component_tag_key(component_info.component_name)
    return {tag_key: component_info.tag}


def normalize_arch(value: str) -> str:
    match value.lower():
        case "aarch64" | "arm64":
            return "arm64"
        case "x86_64" | "amd64":
            return "amd64"
        case _:
            return value


def resolve_platform_digest(
    image_name: str, tag: str, ecr: ECR, cli: DockerClient
) -> str | None:
    repo = f"ndla/{image_name}"
    response = ecr.aws_cli.ecr.batch_get_image(
        repositoryName=repo,
        imageIds=[{"imageTag": tag}],
        acceptedMediaTypes=[
            "application/vnd.docker.distribution.manifest.list.v2+json",
            "application/vnd.oci.image.index.v1+json",
            "application/vnd.docker.distribution.manifest.v2+json",
            "application/vnd.oci.image.manifest.v1+json",
        ],
    )
    images = response.get("images", [])
    if not images:
        return None

    manifest = json.loads(images[0]["imageManifest"])
    manifests = manifest.get("manifests")
    if not manifests:
        return None

    info_fn = cast(Callable[[], dict[str, Any]], getattr(cli, "info"))
    info = info_fn()
    os_type = str(info.get("OSType", "linux")).lower()
    arch = normalize_arch(str(info.get("Architecture", "")))
    for entry in manifests:
        platform = entry.get("platform", {})
        if (
            platform.get("os") == os_type
            and normalize_arch(platform.get("architecture", "")) == arch
        ):
            digest = entry.get("digest")
            if isinstance(digest, str):
                return digest
            return None

    return None


def get_remote_image_name(image_name: str, tag: str) -> str:
    image = f"ndla/{image_name}:{tag}"
    return f"{settings.aws_accounts['prod']}.dkr.ecr.eu-central-1.amazonaws.com/{image}"


def pull_docker_image(image_name: str, tag: str) -> None:
    """Pull a docker image from ECR and re-tag it for local use."""
    cli = docker.from_env(version="auto")
    repo_url = get_remote_image_name(image_name, tag)

    with ECR() as ecr:
        auth_token = ecr.get_login_token()
        digest = resolve_platform_digest(image_name, tag, ecr, cli)

    username, password = (
        b64decode(auth_token["authorizationToken"]).decode("utf-8").split(":")
    )
    auth_config = {
        "username": username,
        "password": password,
        "registry": auth_token["proxyEndpoint"],
    }
    if digest:
        pull_target = (
            f"{settings.aws_accounts['prod']}.dkr.ecr.eu-central-1.amazonaws.com/"
            f"ndla/{image_name}@{digest}"
        )
        info_message(f"Pulling docker image '{pull_target}'")
    else:
        pull_target = repo_url
        info_message(f"Pulling docker image '{pull_target}'")

    info_message("This might take some time...")
    pulled_image = cli.images.pull(pull_target, auth_config=auth_config)

    pulled_image.tag(repo_url)
    # The docker compose files reference the images without the registry
    pulled_image.tag(f"ndla/{image_name}:{tag}")

    if pulled_image:
        milestone_message(f"Docker image '{pull_target}' pulled successfully...")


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
