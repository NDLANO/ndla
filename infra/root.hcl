locals {
  env  = read_terragrunt_config(find_in_parent_folders("env.hcl")).locals
  unit = basename(get_terragrunt_dir())

  state_key_suffix = {
    aws        = "environment"
    kubernetes = "kubernetes-new-terraform"
    auth0      = "auth0"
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
    key                 = "kubernetes/${local.env.env_name}-${local.state_key_suffix[local.unit]}.tfstate"
    region              = "eu-central-1"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = [local.env.account_id]
  }
}

inputs = {
  env_name   = local.env.env_name
  account_id = local.env.account_id
  aws_region = local.env.aws_region
}
