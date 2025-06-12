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

resource "auth0_client" "ndla" {
  name = "NDLA"
  allowed_logout_urls = {
    test = [
      "http://localhost:3000",
      "http://localhost:3000/",
      "http://localhost:3000/login",
      "http://localhost:30019",
      "http://localhost:30019/",
      "http://localhost:30019/login",
      "https://*.ndla.sh/",
      "https://api.h5p-test.ndla.no/admin/logout/callback",
      "https://hub.h5p-test.ndla.no/",
      "https://api.test.ndla.no",
      "https://ed.test.api.ndla.no/",
      "https://ed.test.api.ndla.no/login",
      "https://ed.test.ndla.no/",
      "https://ed.test.ndla.no/login",
      "https://editorial-frontend.test.api.ndla.no/",
      "https://editorial-frontend.test.api.ndla.no/login",
      "https://editorial-frontend.test.ndla.no/",
      "https://editorial-frontend.test.ndla.no/login",
      "https://editorial-frontend*.vercel.app/",
      "https://learningpath-frontend*.vercel.app/",
      "https://learningpath-frontend.test.api.ndla.no/",
      "https://learningpath-frontend.test.api.ndla.no/login",
      "https://learningpath-frontend.test.ndla.no/",
      "https://learningpath-frontend.test.ndla.no/login",
      "https://stier.test.api.ndla.no/",
      "https://stier.test.api.ndla.no/login",
      "https://stier.test.ndla.no/",
      "https://stier.test.ndla.no/login",
      "https://test.api.ndla.no/",
      "https://test.api.ndla.no/login"
    ]
    staging = [
      "http://localhost:3000",
      "http://localhost:3000/",
      "http://localhost:3000/login",
      "http://localhost:30019",
      "http://localhost:30019/",
      "http://localhost:30019/login",
      "https://api.h5p-staging.ndla.no/admin/logout/callback",
      "https://hub.h5p-staging.ndla.no/",
      "https://api.staging.ndla.no",
      "https://ed.staging.api.ndla.no/",
      "https://ed.staging.api.ndla.no/login",
      "https://ed.staging.ndla.no/",
      "https://ed.staging.ndla.no/login",
      "https://editorial-frontend.staging.api.ndla.no/",
      "https://editorial-frontend.staging.api.ndla.no/login",
      "https://editorial-frontend.staging.ndla.no/",
      "https://editorial-frontend.staging.ndla.no/login",
      "https://learningpath-frontend.staging.api.ndla.no/",
      "https://learningpath-frontend.staging.api.ndla.no/login",
      "https://learningpath-frontend.staging.ndla.no/",
      "https://learningpath-frontend.staging.ndla.no/login",
      "https://stier.staging.api.ndla.no/",
      "https://stier.staging.api.ndla.no/login",
      "https://stier.staging.ndla.no/",
      "https://stier.staging.ndla.no/login",
      "https://staging.api.ndla.no/",
      "https://staging.api.ndla.no/login"
    ]
    prod = [
      "https://api.h5p.ndla.no/admin/logout/callback",
      "https://api.ndla.no",
      "https://ed.ndla.no/",
      "https://ed.ndla.no/login",
      "https://editorial-frontend.api.ndla.no/",
      "https://editorial-frontend.api.ndla.no/login",
      "https://learningpath-frontend.api.ndla.no/",
      "https://learningpath-frontend.api.ndla.no/login",
      "https://stier.ndla.no/",
      "https://stier.ndla.no/login"
    ]
  }[var.env_name]
  app_type = "spa"
  callbacks = {
    test = [
      "https://api.h5p-test.ndla.no/admin/login/callback",
      "https://hub.h5p-test.ndla.no/login/callback",
      "https://hub.h5p-test.ndla.no/auth0/callback",
      "http://localhost/",
      "http://localhost/static/oauth2-redirect.html",
      "http://localhost:3000/login/silent-callback",
      "http://localhost:3000/login/success",
      "http://localhost:30007/login/silent-callback",
      "http://localhost:30007/login/success",
      "http://localhost:30019/login/silent-callback",
      "http://localhost:30019/login/success",
      "https://*.ndla.sh/login/silent-callback",
      "https://*.ndla.sh/login/success",
      "https://ed.test.api.ndla.no/login/silent-callback",
      "https://ed.test.api.ndla.no/login/success",
      "https://ed.test.ndla.no/login/silent-callback",
      "https://ed.test.ndla.no/login/success",
      "https://editorial-frontend.test.api.ndla.no/login/silent-callback",
      "https://editorial-frontend.test.api.ndla.no/login/success",
      "https://editorial-frontend.test.ndla.no/login/silent-callback",
      "https://editorial-frontend.test.ndla.no/login/success",
      "https://editorial-frontend*.vercel.app/login/silent-callback",
      "https://editorial-frontend*.vercel.app/login/success",
      "https://learningpath-frontend*.vercel.app/login/silent-callback",
      "https://learningpath-frontend*.vercel.app/login/success",
      "https://learningpath-frontend.test.api.ndla.no/login/silent-callback",
      "https://learningpath-frontend.test.api.ndla.no/login/success",
      "https://learningpath-frontend.test.ndla.no/login/silent-callback",
      "https://learningpath-frontend.test.ndla.no/login/success",
      "https://stier.test.api.ndla.no/login/silent-callback",
      "https://stier.test.api.ndla.no/login/success",
      "https://stier.test.ndla.no/login/silent-callback",
      "https://stier.test.ndla.no/login/success",
      "https://api.test.ndla.no/static/oauth2-redirect.html",
      "https://test.api.ndla.no/static/oauth2-redirect.html"
    ]
    staging = [
      "http://localhost/",
      "http://localhost/static/oauth2-redirect.html",
      "http://localhost:3000/login/silent-callback",
      "http://localhost:3000/login/success",
      "http://localhost:30007/login/silent-callback",
      "http://localhost:30007/login/success",
      "http://localhost:30019/login/silent-callback",
      "http://localhost:30019/login/success",
      "https://api.h5p-staging.ndla.no/admin/login/callback",
      "https://hub.h5p-staging.ndla.no/auth0/callback",
      "https://api.staging.ndla.no/static/oauth2-redirect.html",
      "https://ed.staging.api.ndla.no/login/silent-callback",
      "https://ed.staging.api.ndla.no/login/success",
      "https://ed.staging.ndla.no/login/silent-callback",
      "https://ed.staging.ndla.no/login/success",
      "https://editorial-frontend.staging.api.ndla.no/login/silent-callback",
      "https://editorial-frontend.staging.api.ndla.no/login/success",
      "https://editorial-frontend.staging.ndla.no/login/silent-callback",
      "https://editorial-frontend.staging.ndla.no/login/success",
      "https://learningpath-frontend.staging.api.ndla.no/login/silent-callback",
      "https://learningpath-frontend.staging.api.ndla.no/login/success",
      "https://learningpath-frontend.staging.ndla.no/login/silent-callback",
      "https://learningpath-frontend.staging.ndla.no/login/success",
      "https://staging.api.ndla.no/static/oauth2-redirect.html",
      "https://stier.staging.api.ndla.no/login/silent-callback",
      "https://stier.staging.api.ndla.no/login/success",
      "https://stier.staging.ndla.no/login/silent-callback",
      "https://stier.staging.ndla.no/login/success"
    ]
    prod = [
      "https://api.h5p.ndla.no/admin/login/callback",
      "https://api.ndla.no/static/oauth2-redirect.html",
      "https://ed.ndla.no/login/silent-callback",
      "https://ed.ndla.no/login/success",
      "https://learningpath-frontend.api.ndla.no/login/silent-callback",
      "https://learningpath-frontend.api.ndla.no/login/success",
      "https://stier.api.ndla.no/login/silent-callback",
      "https://stier.api.ndla.no/login/success",
      "https://stier.ndla.no/login/silent-callback",
      "https://stier.ndla.no/login/success"
    ]
  }[var.env_name]
  cross_origin_auth = true
  description       = "Personal authentication"
  grant_types       = ["implicit", "authorization_code"]
  web_origins = {
    test = [
      "http://localhost",
      "http://localhost:3000",
      "https://*.ndla.sh",
      "https://api.h5p-test.ndla.no",
      "https://hub.h5p-test.ndla.no/",
      "https://api.test.ndla.no",
      "https://ed.test.api.ndla.no",
      "https://ed.test.ndla.no",
      "https://editorial-frontend.test.api.ndla.no",
      "https://editorial-frontend.test.ndla.no",
      "https://editorial-frontend*.vercel.app",
      "https://learningpath-frontend*.vercel.app",
      "https://learningpath-frontend.test.api.ndla.no",
      "https://learningpath-frontend.test.ndla.no",
      "https://stier.test.api.ndla.no",
      "https://stier.test.ndla.no",
      "https://test.api.ndla.no"
    ]
    staging = [
      "http://localhost",
      "http://localhost:3000",
      "https://*.ndla.sh",
      "https://api.h5p-staging.ndla.no",
      "https://hub.h5p-staging.ndla.no",
      "https://api.staging.ndla.no",
      "https://ed.staging.api.ndla.no",
      "https://ed.staging.ndla.no",
      "https://editorial-frontend.staging.api.ndla.no",
      "https://editorial-frontend.staging.ndla.no",
      "https://learningpath-frontend.staging.api.ndla.no",
      "https://learningpath-frontend.staging.ndla.no",
      "https://staging.api.ndla.no",
      "https://stier.staging.api.ndla.no",
      "https://stier.staging.ndla.no"
    ]
    prod = [
      "https://*.ndla.sh",
      "https://api.h5p.ndla.no",
      "https://api.ndla.no",
      "https://ed.api.ndla.no",
      "https://ed.ndla.no",
      "https://editorial-frontend.api.ndla.no",
      "https://learningpath-frontend.api.ndla.no",
      "https://stier.api.ndla.no",
      "https://stier.ndla.no"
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
  callbacks         = var.env_name == "prod" ? ["http://localhost/", "http://localhost/swagger/", "http://localhost:3000/login/success"] : []
  cross_origin_auth = true
  grant_types       = var.env_name == "prod" ? ["implicit", "authorization_code", "client_credentials", "password", "refresh_token", "http://auth0.com/oauth/grant-type/password-realm", "http://auth0.com/oauth/legacy/grant-type/ro", "http://auth0.com/oauth/legacy/grant-type/ro/jwt-bearer", "http://auth0.com/oauth/legacy/grant-type/delegation/refresh_token", "http://auth0.com/oauth/legacy/grant-type/delegation/id_token", "http://auth0.com/oauth/legacy/grant-type/access_token", "http://auth0.com/oauth/grant-type/mfa-oob", "http://auth0.com/oauth/grant-type/mfa-otp", "http://auth0.com/oauth/grant-type/mfa-recovery-code"] : ["implicit", "authorization_code", "client_credentials", "refresh_token"]
  oidc_conformant   = false
  jwt_configuration {
    alg                 = "HS256"
    lifetime_in_seconds = 3600
  }
}

resource "auth0_client" "open_public_test" {
  name              = "open-public-test"
  allowed_origins   = ["http://localhost:6006", "https://*.ndla.sh", "https://designmanual.ndla.no"]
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

resource "auth0_client" "learningpath_frontend" {
  name              = "learningpath-frontend"
  app_type          = "non_interactive"
  cross_origin_auth = true
  description       = "Client for learningpath-frontend without personal auth"
  grant_types       = ["client_credentials"]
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
