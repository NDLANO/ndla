removed {
  from = aws_iam_account_alias.alias
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user.guttorm_hveem
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user_policy_attachment.guttorm_hveem_policy
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user_policy_attachment.guttorm_hveem_change_password
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_role.release_role
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_role_policy.ecr_repo_access_for_release
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user.edlib
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user_policy_attachment.edlib_policy
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user_policy_attachment.edlib_change_password
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user.ndla_release
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user_policy.ndla_release
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user.statisk-release
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user_policy.statisk-s3-policy
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_user.iam-users
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_group.admin
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_group_membership.admin
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_group_policy.prod_access
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_group_policy.staging_access
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_group_policy_attachment.admin
  lifecycle {
    destroy = false
  }
}
