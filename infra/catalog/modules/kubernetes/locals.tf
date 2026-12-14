locals {
  is_aws     = var.env_name != "local"
  aws_count  = local.is_aws ? 1 : 0
  lookup_env = var.env_name == "local" ? "test" : var.env_name

  tld = var.dns_root_domain
  host_helpers = {
    tld                  = local.tld
    grafana              = "grafana.${local.tld}"
    api_gateway          = "api.${local.tld}"
    images               = "images.${local.tld}"
    ndlafrontend         = "www.${local.tld}"
    editorialfrontend    = "ed.${local.tld}"
    learningpathfrontend = "stier.${local.tld}"
    bookstack_kvalitet   = "kvalitet.${local.tld}"
    matomo_domain        = "tall.${local.tld}"
    arena                = "arena.${local.tld}"
    airbyte              = "airbyte.${local.tld}"
    metabase_domain      = "metabase.${local.tld}"
    blogg                = "blogg.${local.tld}"
    edlib_hub            = "hub.h5p.${local.tld}"
    edlib_ca             = "ca.h5p.${local.tld}"
    edlib                = "h5p.${local.tld}"
  }
}
