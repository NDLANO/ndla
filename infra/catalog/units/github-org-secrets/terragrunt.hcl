include "root" {
  path = find_in_parent_folders("root.hcl")
}

terraform {
  source                   = "${dirname(find_in_parent_folders("root.hcl"))}//catalog/modules/github-org-secrets"
  copy_terraform_lock_file = false
  exclude_from_copy        = ["local/**"]
}
