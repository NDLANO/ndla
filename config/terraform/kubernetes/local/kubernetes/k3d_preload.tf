
locals {
  ecr_repo              = "950645517739.dkr.ecr.eu-central-1.amazonaws.com"
  apps_to_build_locally = ["search-engine"]
  images = [
    "ndla/search-engine:SNAPSHOT"
  ]
  k3d_cluster_name = "ndlalocal"
}

resource "null_resource" "import_images" {
  depends_on = [module.kubernetes]
  triggers = {
    apps = join(",", local.apps_to_build_locally)
  }

  provisioner "local-exec" {
    command = <<EOF

aws ecr get-login-password --region eu-central-1 | docker login --username AWS --password-stdin ${local.ecr_repo}

for app in ${join(" ", local.apps_to_build_locally)}; do
  cd $NDLA_HOME/$app
  ./build.sh SNAPSHOT
  k3d image import "ndla/$app:SNAPSHOT" -c ${local.k3d_cluster_name}
done
EOF
  }
}
