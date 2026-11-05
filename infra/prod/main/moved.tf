import {
  for_each = toset(["edlib-hub", "edlib-contentauthor"])
  to       = module.prod.aws_cloudwatch_log_group.log_group[each.key]
  id       = "prod-${each.key}"
}
