include "root" {
  path = find_in_parent_folders("root.hcl")
}

terraform {
  source                   = "${find_in_parent_folders("catalog/modules")}//local-s3-buckets"
  copy_terraform_lock_file = false
}
