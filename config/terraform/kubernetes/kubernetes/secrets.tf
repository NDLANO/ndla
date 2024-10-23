locals {
  secret_path  = "${path.module}/../../../secrets/kubernetes_secrets"
  secret_files = fileset(local.secret_path, "*.yaml")
}

resource "kubernetes_secret" "generated-secrets" {
  # NOTE: If this logic is updated, please also update the documentation at `${secret_path}/README.md`

  for_each = {
    // Terraform for_each loops are not very readable, but this just creates a config_map
    // for each one in the secret directory that has a value for the current environment
    for file_name in fileset(local.secret_path, "*.yaml") : file_name =>
    merge(
      # Lookup shared environment variables
      lookup(try(yamldecode(file("${local.secret_path}/${file_name}")), {}), "all", {}),
      # Lookup environment variable for specific file
      lookup(try(yamldecode(file("${local.secret_path}/${file_name}")), {}), var.env_name, {})
    )
    # Avoid creating the secret altogether if there are no secrets for the environment
    # and allow_empty_secret is not set.
    if
    lookup(try(yamldecode(file("${local.secret_path}/${file_name}")), {}), var.env_name, null) != null
    || lookup(try(yamldecode(file("${local.secret_path}/${file_name}")), {}), "all", null) != null
    || lookup(try(yamldecode(file("${local.secret_path}/${file_name}")), {}), "allow_empty_secret", false)
  }

  metadata {
    name      = trimsuffix(each.key, ".yaml")
    namespace = lookup(try(yamldecode(file("${local.secret_path}/${each.key}")), {}), "namespace", "default")
  }

  type = "Opaque"
  data = { for k, v in each.value : k => v }
}
