resource "auth0_resource_server" "auth0_management_api" {
  allow_offline_access = false
  consent_policy       = jsonencode(null)
  enforce_policies     = null
  identifier = {
    test    = "https://ndla-test.eu.auth0.com/api/v2/"
    staging = "https://ndla-staging.eu.auth0.com/api/v2/"
    prod    = "https://ndla.eu.auth0.com/api/v2/"
  }[var.env_name]
  name                                            = "Auth0 Management API"
  signing_alg                                     = "RS256"
  signing_secret                                  = null
  skip_consent_for_verifiable_first_party_clients = false
  token_dialect                                   = null
  token_lifetime                                  = 600
  token_lifetime_for_web                          = 7200
  verification_location                           = null
  authorization_details {
    disable = true
    type    = null
  }
  proof_of_possession {
    disable   = true
    mechanism = null
    required  = false
  }
  token_encryption {
    disable = true
    format  = null
  }
}

resource "auth0_resource_server" "ndla_system_auth" {
  allow_offline_access                            = false
  consent_policy                                  = jsonencode(null)
  enforce_policies                                = true
  identifier                                      = "ndla_system"
  name                                            = "NDLA system auth"
  signing_alg                                     = "RS256"
  signing_secret                                  = null
  skip_consent_for_verifiable_first_party_clients = true
  token_dialect                                   = "access_token_authz"
  token_lifetime                                  = 14400
  token_lifetime_for_web                          = 14400
  verification_location                           = null
  authorization_details {
    disable = true
    type    = null
  }
  proof_of_possession {
    disable   = true
    mechanism = null
    required  = false
  }
  token_encryption {
    disable = true
    format  = null
  }
}
