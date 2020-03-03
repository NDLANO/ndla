//module "pdf_lambda" {
//  source      = "./lambda_function"
//  entry_point = "aws.handler"
//  env_name    = var.env_name
//  filepath    = "../../scripts/pdf.zip"
//  name        = "pdf-lambda-func-${var.env_name}"
//  runtime     = "nodejs8.10"
//  memory_size = "512"
//  timeout     = "30"
//
//  environment_vars = {
//    "NDLA_ENVIRONMENT" = var.env_name
//  }
//}
//
//locals {
//  endpoint_part = "export"
//}
//
//resource "aws_api_gateway_rest_api" "pdf_rest_api" {
//  name        = "pdf-download-rest-api-${var.env_name}"
//  description = "PDF Download api-gateway ${var.env_name}"
//
//  binary_media_types = [
//    "*/*",
//    "application/pdf",
//  ]
//}
//
//resource "aws_api_gateway_resource" "proxy" {
//  rest_api_id = aws_api_gateway_rest_api.pdf_rest_api.id
//  parent_id   = aws_api_gateway_rest_api.pdf_rest_api.root_resource_id
//  path_part   = local.endpoint_part
//}
//
//resource "aws_api_gateway_method" "proxy" {
//  rest_api_id   = aws_api_gateway_rest_api.pdf_rest_api.id
//  resource_id   = aws_api_gateway_resource.proxy.id
//  http_method   = "GET"
//  authorization = "NONE"
//}
//
//resource "aws_api_gateway_integration" "lambda" {
//  rest_api_id = aws_api_gateway_rest_api.pdf_rest_api.id
//  resource_id = aws_api_gateway_method.proxy.resource_id
//  http_method = aws_api_gateway_method.proxy.http_method
//
//  integration_http_method = "POST"
//  type                    = "AWS_PROXY"
//  uri                     = module.pdf_lambda.invoke_arn
//}
//
//resource "aws_api_gateway_deployment" "pdf_api_deployment" {
//  depends_on = [aws_api_gateway_integration.lambda]
//
//  rest_api_id = aws_api_gateway_rest_api.pdf_rest_api.id
//  stage_name  = "pdf"
//}
//
//resource "aws_lambda_permission" "apigw" {
//  statement_id  = "AllowAPIGatewayInvoke"
//  action        = "lambda:InvokeFunction"
//  function_name = module.pdf_lambda.arn
//  principal     = "apigateway.amazonaws.com"
//
//  source_arn = "${aws_api_gateway_rest_api.pdf_rest_api.execution_arn}/*/${local.endpoint_part}"
//}
//
//output "pdf-export-host" {
//  value = "${aws_api_gateway_rest_api.pdf_rest_api.id}.execute-api.${var.aws_region}.amazonaws.com"
//}
//
//output "pdf-export-url" {
//  value = "${aws_api_gateway_deployment.pdf_api_deployment.invoke_url}/${local.endpoint_part}"
//}
//
