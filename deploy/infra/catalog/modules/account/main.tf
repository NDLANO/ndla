resource "aws_iam_account_alias" "alias" {
  account_alias = var.account_alias
}

module "prod" {
  source = "./prod"
  count  = var.env_name == "prod" ? 1 : 0
}

module "staging" {
  source = "./staging"
  count  = var.env_name == "staging" ? 1 : 0
}

module "test" {
  source = "./test"
  count  = var.env_name == "test" ? 1 : 0
}
