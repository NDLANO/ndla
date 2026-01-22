
locals {
  ecr_repo              = "950645517739.dkr.ecr.eu-central-1.amazonaws.com"
  apps_to_build_locally = ["search-engine"]
  component_images      = values(tomap(module.kubernetes.component_images))
  images_to_import      = concat(["ndla/search-engine:SNAPSHOT"], local.component_images)

  k3d_cluster_name = "ndlalocal"
}

resource "null_resource" "import_images" {
  depends_on = [module.kubernetes]
  triggers = {
    apps = join(",", concat(local.apps_to_build_locally, local.images_to_import))
  }

  provisioner "local-exec" {
    command = <<EOF

set -euo pipefail

aws ecr get-login-password --region eu-central-1 | docker login --username AWS --password-stdin ${local.ecr_repo}

for app in ${join(" ", local.apps_to_build_locally)}; do
  cd $NDLA_HOME/$app
  ./build.sh SNAPSHOT
done

normalize_arch() {
  case "$1" in
    aarch64|arm64) echo "arm64" ;;
    x86_64|amd64) echo "amd64" ;;
    *) echo "$1" ;;
  esac
}

pull_image() {
  image="$1"
  raw_manifest="$(docker buildx imagetools inspect --raw "$image" 2>/dev/null || true)"

  if [ -n "$raw_manifest" ]; then
    media_type="$(printf '%s' "$raw_manifest" | jq -r '.mediaType // empty')"
    if [ "$media_type" = "application/vnd.docker.distribution.manifest.list.v2+json" ] || \
       [ "$media_type" = "application/vnd.oci.image.index.v1+json" ]; then
      os="$(docker info --format '{{.OSType}}')"
      arch="$(normalize_arch "$(docker info --format '{{.Architecture}}')")"
      digest="$(printf '%s' "$raw_manifest" \
        | jq -r --arg os "$os" --arg arch "$arch" \
          '.manifests[] | select(.platform.os==$os and .platform.architecture==$arch) | .digest' \
        | head -n1)"

      if [ -z "$digest" ] || [ "$digest" = "null" ]; then
        echo "No matching manifest for $image ($os/$arch)" >&2
        return 1
      fi

      echo "Pulling image for $os/$arch: $image@$digest"
      docker pull "$image@$digest"
      echo "Tagging $image@$digest as $image"
      docker tag "$image@$digest" "$image"
      return 0
    fi
  fi

  echo "Pulling image: $image"
  docker pull "$image"
}

# Making sure all images are pulled locally
for image in ${join(" ", local.component_images)}; do
  pull_image "$image"
done

for image in ${join(" ", local.images_to_import)}; do
  echo "Importing image: $image"
  k3d image import --mode direct -c ${local.k3d_cluster_name} $image
done


EOF
  }
}
