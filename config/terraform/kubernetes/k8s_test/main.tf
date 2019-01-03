module "k8s_test" {
  source = "../environment"
  env_name = "${var.env_name}"
  map_users = [
    {
      user_arn = "arn:aws:iam::784120951859:user/hennar"
      username = "hennar",
      group = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/jonnat"
      username = "jonnat",
      group = "system:masters"
    }
  ]

  map_accounts = [
    "784120951859"
  ]
}