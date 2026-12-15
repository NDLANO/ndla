include "root" {
  path = find_in_parent_folders("root.hcl")
}

terraform {
  source                   = "${find_in_parent_folders("catalog/modules")}//github-org-secrets"
  copy_terraform_lock_file = false
}
