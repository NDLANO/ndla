resource "auth0_tenant" "tenant" {
  allowed_logout_urls = var.env_name == "prod" ? ["https://edndla.zendesk.com/"] : []
  enabled_locales     = var.env_name == "test" ? ["en", "nb", "nn"] : ["en"]
  friendly_name       = var.env_name == "test" ? "NDLA" : null
  picture_url         = var.env_name == "test" ? "https://ndla.no/static/logo.png" : null
  oidc_logout {
    rp_logout_end_session_endpoint_discovery = true
  }
  flags {
    allow_legacy_delegation_grant_types    = true
    allow_legacy_ro_grant_types            = true
    allow_legacy_tokeninfo_endpoint        = true
    enable_idtoken_api2                    = true
    enable_legacy_profile                  = true
    enable_client_connections              = false
    enable_pipeline2                       = false
    disable_management_api_sms_obfuscation = false
  }
}
