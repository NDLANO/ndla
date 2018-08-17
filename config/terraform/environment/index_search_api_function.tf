module "index_search_api_function" {
  source = "./scheduled_lambda_function"

  name = "IndexSearchApiFunction"
  env_name = "${var.env_name}"
  description = "Indexes search-api and sends errors to slack"
  filepath = "scripts/index_searchapi.zip"
  entry_point = "index_searchapi.lambda_handler"
  timeout = 300
  environemnt_vars = {
    SLACK_TOKEN = "***REMOVED***"
    NDLA_CLIENT_ID = "BUlxQLaHBHf074D7eIIZuKar2fr54BPh"
    NDLA_CLIENT_SECRET = "***REMOVED***"
    NDLA_ENVIRONMENT = "${var.env_name}"
  }
  subnet_ids = ["${aws_subnet.private_a.id}", "${aws_subnet.private_b.id}"]
  security_group_ids = ["${module.search-api-component.instance_security_group_id}"]

  schedule_expression = "rate(20 minutes)"
}
