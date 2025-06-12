resource "auth0_tenant" "tenant" {
  acr_values_supported                          = []
  allow_organization_name_in_authentication_api = false
  allowed_logout_urls                           = var.env_name == "prod" ? ["https://edndla.zendesk.com/"] : []
  customize_mfa_in_postlogin_action             = false
  default_audience                              = null
  default_directory                             = null
  default_redirection_uri                       = null
  disable_acr_values_supported                  = true
  enabled_locales                               = var.env_name == "test" ? ["en", "nb", "nn"] : ["en"]
  friendly_name                                 = var.env_name == "test" ? "NDLA" : null
  idle_session_lifetime                         = 72
  picture_url                                   = var.env_name == "test" ? "https://ndla.no/static/logo.png" : null
  pushed_authorization_requests_supported       = false
  sandbox_version                               = var.env_name == "prod" ? "18" : "22"
  session_lifetime                              = 168
  support_email                                 = null
  support_url                                   = null
  flags {
    allow_legacy_delegation_grant_types    = var.env_name == "staging" ? false : true
    allow_legacy_ro_grant_types            = var.env_name == "staging" ? false : true
    allow_legacy_tokeninfo_endpoint        = var.env_name == "staging" ? false : true
    dashboard_insights_view                = false
    dashboard_log_streams_next             = false
    disable_clickjack_protection_headers   = true
    disable_fields_map_fix                 = false
    disable_management_api_sms_obfuscation = false
    enable_adfs_waad_email_verification    = false
    enable_apis_section                    = false
    enable_client_connections              = false
    enable_custom_domain_in_emails         = false
    enable_dynamic_client_registration     = false
    enable_idtoken_api2                    = var.env_name == "staging" ? false : true
    enable_legacy_logs_search_v2           = false
    enable_legacy_profile                  = var.env_name == "staging" ? false : true
    enable_pipeline2                       = false
    enable_public_signup_user_exists_error = true
    enable_sso                             = var.env_name == "prod" ? false : true
    mfa_show_factor_list_on_enrollment     = false
    no_disclose_enterprise_connections     = false
    remove_alg_from_jwks                   = false
    revoke_refresh_token_grant             = false
    use_scope_descriptions_for_consent     = false
  }
  mtls {
    disable                 = true
    enable_endpoint_aliases = false
  }
  oidc_logout {
    rp_logout_end_session_endpoint_discovery = false
  }
  session_cookie {
    mode = null
  }
  sessions {
    oidc_logout_prompt_enabled = false
  }
}