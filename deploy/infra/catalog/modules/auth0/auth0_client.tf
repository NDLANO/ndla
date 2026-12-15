resource "auth0_client" "article_publish" {
  name              = "article-publish"
  app_type          = "non_interactive"
  description       = "Client for publishing articles from draft-api to article-api"
  grant_types       = ["client_credentials"]
  cross_origin_auth = true
  addons {}
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 1800
  }
}

resource "auth0_client" "management_client" {
  name              = "management_client"
  app_type          = "non_interactive"
  cross_origin_auth = true
  description       = "Admin access"
  grant_types       = ["client_credentials"]
  addons {
  }
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 36000
  }
}

locals {
  localhost_dev_urls          = [for port in range(3000, 3010) : "http://localhost:${port}"]
  localhost_dev_logout_urls   = flatten([for url in local.localhost_dev_urls : [url, "${url}/", "${url}/login"]])
  localhost_dev_callback_urls = flatten([for url in local.localhost_dev_urls : ["${url}/login/silent-callback", "${url}/login/success"]])
}

resource "auth0_client" "ndla" {
  name = "NDLA"
  allowed_logout_urls = {
    test = concat(local.localhost_dev_logout_urls, [
      "http://localhost:30019",
      "http://localhost:30019/",
      "http://localhost:30019/login",
      "https://api.local.ndla.no",
      "https://ed.local.ndla.no/",
      "https://ed.local.ndla.no/login",
      "https://api.h5p-test.ndla.no/admin/logout/callback",
      "https://hub.h5p-test.ndla.no/",
      "https://hub.h5p.local.ndla.no/",
      "https://hub.h5p.test.ndla.no/",
      "https://api.test.ndla.no",
      "https://ed.test.ndla.no/",
      "https://ed.test.ndla.no/login",
      "https://editorial-frontend*.vercel.app/",
    ])
    staging = concat(local.localhost_dev_logout_urls, [
      "http://localhost:30019",
      "http://localhost:30019/",
      "http://localhost:30019/login",
      "https://api.h5p-staging.ndla.no/admin/logout/callback",
      "https://hub.h5p-staging.ndla.no/",
      "https://hub.h5p.staging.ndla.no/",
      "https://api.staging.ndla.no",
      "https://ed.staging.ndla.no/",
      "https://ed.staging.ndla.no/login",
    ])
    prod = [
      "https://api.h5p.ndla.no/admin/logout/callback",
      "https://api.ndla.no",
      "https://ed.ndla.no/",
      "https://ed.ndla.no/login",
      "https://hub.h5p.ndla.no/",
    ]
  }[var.env_name]
  app_type = "spa"
  callbacks = {
    test = concat(local.localhost_dev_callback_urls, [
      "https://api.h5p-test.ndla.no/admin/login/callback",
      "https://hub.h5p-test.ndla.no/login/callback",
      "https://hub.h5p-test.ndla.no/auth0/callback",
      "https://hub.h5p.test.ndla.no/login/callback",
      "https://hub.h5p.test.ndla.no/auth0/callback",
      "https://hub.h5p.local.ndla.no/login/callback",
      "https://hub.h5p.local.ndla.no/auth0/callback",
      "http://localhost/",
      "http://localhost/static/oauth2-redirect.html",
      "http://localhost:3000/static/oauth2-redirect.html",
      "http://localhost:30019/login/silent-callback",
      "http://localhost:30019/login/success",
      "https://api.local.ndla.no/static/oauth2-redirect.html",
      "https://ed.local.ndla.no/login/silent-callback",
      "https://ed.local.ndla.no/login/success",
      "https://editorial-frontend*.vercel.app/login/silent-callback",
      "https://editorial-frontend*.vercel.app/login/success",
      "https://api.test.ndla.no/static/oauth2-redirect.html",
      "https://ed.test.ndla.no/login/silent-callback",
      "https://ed.test.ndla.no/login/success",
    ])
    staging = concat(local.localhost_dev_callback_urls, [
      "http://localhost/",
      "http://localhost/static/oauth2-redirect.html",
      "http://localhost:30019/login/silent-callback",
      "http://localhost:30019/login/success",
      "https://api.h5p-staging.ndla.no/admin/login/callback",
      "https://hub.h5p-staging.ndla.no/auth0/callback",
      "https://hub.h5p.staging.ndla.no/login/callback",
      "https://hub.h5p.staging.ndla.no/auth0/callback",
      "https://api.staging.ndla.no/static/oauth2-redirect.html",
      "https://ed.staging.ndla.no/login/silent-callback",
      "https://ed.staging.ndla.no/login/success",
    ])
    prod = [
      "https://api.h5p.ndla.no/admin/login/callback",
      "https://api.ndla.no/static/oauth2-redirect.html",
      "https://ed.ndla.no/login/silent-callback",
      "https://ed.ndla.no/login/success",
      "https://hub.h5p.ndla.no/login/callback",
      "https://hub.h5p.ndla.no/auth0/callback",
    ]
  }[var.env_name]
  cross_origin_auth                                    = true
  description                                          = "Personal authentication"
  oidc_conformant                                      = true
  grant_types                                          = ["implicit", "authorization_code", "refresh_token"]
  skip_non_verifiable_callback_uri_confirmation_prompt = { test = true, staging = false, prod = false }[var.env_name]
  refresh_token {
    rotation_type   = "rotating"
    expiration_type = "expiring"
    leeway          = 0
    // How long an *unused* refresh token will be valid. Gets reset when rotating refresh token.
    idle_token_lifetime          = 2592000 // 30 days
    infinite_idle_token_lifetime = false
    // The absolute lifetime of a refresh token "family". Does *not* get reset when a refresh token is rotated!
    token_lifetime          = 5184000 // 60 days
    infinite_token_lifetime = false
  }
  web_origins = {
    test = concat(local.localhost_dev_urls, [
      "http://localhost",
      "https://api.local.ndla.no",
      "https://ed.local.ndla.no",
      "https://api.h5p-test.ndla.no",
      "https://hub.h5p-test.ndla.no/",
      "https://hub.h5p.test.ndla.no/",
      "https://api.test.ndla.no",
      "https://ed.test.ndla.no",
      "https://editorial-frontend*.vercel.app",
    ])
    staging = concat(local.localhost_dev_urls, [
      "http://localhost",
      "https://api.h5p-staging.ndla.no",
      "https://hub.h5p-staging.ndla.no",
      "https://hub.h5p.staging.ndla.no",
      "https://api.staging.ndla.no",
      "https://ed.staging.ndla.no",
    ])
    prod = [
      "https://api.h5p.ndla.no",
      "https://hub.h5p.ndla.no",
      "https://api.ndla.no",
      "https://ed.ndla.no",
    ]
  }[var.env_name]
  addons {
  }
  jwt_configuration {
    alg                 = "RS256"
    lifetime_in_seconds = 14400
  }
}

resource "auth0_client" "content_import" {
  name              = "content-import"
  app_type          = "non_interactive"
  cross_origin_auth = true
  description       = "Client for importing content from existing environment"
  grant_types       = ["client_credentials"]
  addons {
  }
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 1800
  }
}

resource "auth0_client" "now_sh" {
  name              = "now.sh"
  count             = var.env_name == "test" ? 1 : 0
  allowed_origins   = ["https://*.ndla.sh"]
  app_type          = "non_interactive"
  cross_origin_auth = true
  description       = "Client for deployments to now.sh"
  grant_types       = ["client_credentials"]
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 1800
  }
}

resource "auth0_client" "editorial_frontend" {
  name              = "editorial-frontend"
  app_type          = "non_interactive"
  cross_origin_auth = true
  description       = "Client for editorial-frontend without personal auth"
  sso               = true
  grant_types       = ["client_credentials"]
  addons {
  }
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 1800
  }
}

resource "auth0_client" "zendesk" {
  name              = "Zendesk"
  app_type          = "zendesk"
  callbacks         = ["https://edndla.zendesk.com/access/saml"]
  cross_origin_auth = true
  description       = "SSO Client for zendesk."
  grant_types       = ["authorization_code", "implicit", "refresh_token", "client_credentials"]
  oidc_conformant   = true
  sso               = true
  sso_disabled      = false
  web_origins       = []
  addons {
    zendesk {
      account_name = "edndla"
    }
  }
  jwt_configuration {
    alg                 = "RS256"
    lifetime_in_seconds = 36000
  }
}

resource "auth0_client" "default_app" {
  name              = "Default App"
  callbacks         = []
  cross_origin_auth = true
  grant_types       = ["implicit", "authorization_code", "client_credentials", "refresh_token"]
  oidc_conformant   = false
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 3600
  }
}

resource "auth0_client" "open_public_test" {
  name              = "open-public-test"
  allowed_origins   = ["http://localhost:6006", "https://frontend-packages-*.vercel.app", "https://designmanual.ndla.no"]
  app_type          = "non_interactive"
  cross_origin_auth = true
  description       = "Open test client. Secret publicly available in repos, and shouldn't be used for \"real\" traffic."
  grant_types       = ["client_credentials"]
  addons {
  }
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 1800
  }
}

resource "auth0_client" "test_client" {
  name              = "test-client"
  app_type          = "non_interactive"
  cross_origin_auth = true
  description       = "Client with full access to the test environment"
  grant_types       = ["client_credentials"]
  addons {
  }
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 1800
  }
}

resource "auth0_client" "cerpus" {
  count             = contains(["staging", "prod"], var.env_name) ? 1 : 0
  name              = "cerpus"
  description       = "Client for Cerpus"
  app_type          = "non_interactive"
  cross_origin_auth = true
  grant_types       = ["client_credentials"]
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 1800
  }
}

resource "auth0_client" "tv2" {
  count             = var.env_name == "prod" ? 1 : 0
  name              = "tv2"
  description       = "Client for TV2 Skole."
  app_type          = "non_interactive"
  cross_origin_auth = true
  grant_types       = ["client_credentials"]
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 1800
  }
}
