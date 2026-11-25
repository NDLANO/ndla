moved {
  from = module.staging
  to   = module.environment
}

import {
  for_each = toset(["edlib-hub", "edlib-contentauthor"])
  to       = module.environment.aws_cloudwatch_log_group.log_group[each.key]
  id       = "staging-${each.key}"
}
