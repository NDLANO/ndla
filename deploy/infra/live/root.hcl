locals {
  env  = read_terragrunt_config(find_in_parent_folders("env.hcl")).locals
  unit = basename(get_terragrunt_dir())

  legacy_state_keys = {
    auth0      = "kubernetes/${local.env.env_name}-auth0.tfstate"
    aws        = "kubernetes/${local.env.env_name}-environment.tfstate"
    kubernetes = "kubernetes/${local.env.env_name}-kubernetes-new-terraform.tfstate"
  }
}

remote_state {
  backend = "s3"
  generate = {
    path      = "backend.tf"
    if_exists = "overwrite_terragrunt"
  }
  config = {
    bucket              = "terraform-state-files.ndla"
    key                 = lookup(local.legacy_state_keys, local.unit, "${local.env.env_name}/${local.unit}/tofu.tfstate")
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = [local.env.account_id]
  }
}

inputs = {
  env_name        = local.env.env_name
  account_id      = local.env.account_id
  aws_region      = local.env.aws_region
  dns_root_domain = local.env.dns_root_domain
}
