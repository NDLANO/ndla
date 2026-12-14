output "gateway" {
  value = {
    namespace             = local.kgateway_namespace
    edge_gateway_name     = local.gateway_name
    internal_gateway_name = local.internal_gateway_name
    jwt_sub_header        = local.jwt_sub_header
  }
}
