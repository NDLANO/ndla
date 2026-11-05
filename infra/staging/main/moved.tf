import {
  for_each = toset(["edlib-hub", "edlib-contentauthor"])
  to       = module.staging.aws_cloudwatch_log_group.log_group[each.key]
  id       = "staging-${each.key}"
}
