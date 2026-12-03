locals {
  only_in_prod    = var.env_name == "prod" ? toset(["prod"]) : toset([])
  only_in_staging = var.env_name == "staging" ? toset(["staging"]) : toset([])
  only_in_test    = var.env_name == "test" ? toset(["test"]) : toset([])
}

import {
  to = aws_iam_account_alias.alias
  id = var.account_alias
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_iam_user.guttorm_hveem
  id       = "guttorm.hveem"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_iam_user_policy_attachment.guttorm_hveem_policy
  id       = "guttorm.hveem/arn:aws:iam::aws:policy/CloudWatchReadOnlyAccess"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_iam_user_policy_attachment.guttorm_hveem_change_password
  id       = "guttorm.hveem/arn:aws:iam::aws:policy/IAMUserChangePassword"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_iam_role.release_role
  id       = "releaseAccess"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_iam_role_policy.ecr_repo_access_for_release
  id       = "releaseAccess:terraform-20190731122200838900000001"
}

import {
  for_each = local.only_in_staging
  to       = module.staging[0].aws_iam_user.edlib
  id       = "edlib"
}

import {
  for_each = local.only_in_staging
  to       = module.staging[0].aws_iam_user_policy_attachment.edlib_policy
  id       = "edlib/arn:aws:iam::aws:policy/CloudWatchReadOnlyAccess"
}

import {
  for_each = local.only_in_staging
  to       = module.staging[0].aws_iam_user_policy_attachment.edlib_change_password
  id       = "edlib/arn:aws:iam::aws:policy/IAMUserChangePassword"
}

import {
  for_each = local.only_in_test
  to       = module.test[0].aws_iam_user.ndla_release
  id       = "ndla-release"
}

import {
  for_each = local.only_in_test
  to       = module.test[0].aws_iam_user_policy.ndla_release
  id       = "ndla-release:travisci-assumerole-policy"
}

import {
  for_each = local.only_in_test
  to       = module.test[0].aws_iam_user.statisk-release
  id       = "statisk-release"
}

import {
  for_each = local.only_in_test
  to       = module.test[0].aws_iam_user_policy.statisk-s3-policy
  id       = "statisk-release:statisk-s3-policy"
}

import {
  for_each = var.env_name == "test" ? toset(["gv", "jonnat", "amatho", "irle"]) : toset([])
  to       = module.test[0].aws_iam_user.iam-users[each.key]
  id       = each.key
}

import {
  for_each = local.only_in_test
  to       = module.test[0].aws_iam_group.admin
  id       = "Administrators"
}

import {
  for_each = local.only_in_test
  to       = module.test[0].aws_iam_group_policy.prod_access
  id       = "Administrators:AccessNDLAProd"
}

import {
  for_each = local.only_in_test
  to       = module.test[0].aws_iam_group_policy.staging_access
  id       = "Administrators:AccessNDLAStaging"
}

import {
  for_each = local.only_in_test
  to       = module.test[0].aws_iam_group_policy_attachment.admin
  id       = "Administrators/arn:aws:iam::aws:policy/AdministratorAccess"
}
