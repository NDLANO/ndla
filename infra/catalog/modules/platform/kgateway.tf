module "kgateway" {
  source              = "./kgateway"
  depends_on          = [kubectl_manifest.gateway_api]
  aws_count           = local.aws_count
  env_name            = var.env_name
  tld                 = var.dns_root_domain
  cluster_issuer_name = local.cluster_issuer_name
}
