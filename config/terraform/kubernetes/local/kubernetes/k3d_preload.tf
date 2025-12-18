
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

aws ecr get-login-password --region eu-central-1 | docker login --username AWS --password-stdin ${local.ecr_repo}

for app in ${join(" ", local.apps_to_build_locally)}; do
  cd $NDLA_HOME/$app
  ./build.sh SNAPSHOT
done

# Making sure all images are pulled locally
for image in ${join(" ", local.component_images)}; do
  echo "Pulling image: $image"
  docker pull $image
done

for image in ${join(" ", local.images_to_import)}; do
  echo "Importing image: $image"
  k3d image import -c ${local.k3d_cluster_name} $image
done


EOF
  }
}
