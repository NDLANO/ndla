import {
  for_each = toset(["edlib-hub", "edlib-contentauthor"])
  to       = module.test.aws_cloudwatch_log_group.log_group[each.key]
  id       = "test-${each.key}"
}
