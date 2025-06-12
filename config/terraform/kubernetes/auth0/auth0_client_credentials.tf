resource "auth0_client_credentials" "editorial_frontend" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.editorial_frontend.client_id
}

resource "auth0_client_credentials" "content_import" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.content_import.client_id
}

resource "auth0_client_credentials" "ndla" {
  authentication_method = "none"
  client_id             = auth0_client.ndla.client_id
}

resource "auth0_client_credentials" "zendesk" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.zendesk.client_id
}

resource "auth0_client_credentials" "default_app" {
  authentication_method = var.env_name == "prod" ? "client_secret_post" : "client_secret_basic"
  client_id             = auth0_client.default_app.client_id
}

resource "auth0_client_credentials" "article_publish" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.article_publish.client_id
}

resource "auth0_client_credentials" "management_client" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.management_client.client_id
}

resource "auth0_client_credentials" "test_client" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.test_client.client_id
}

resource "auth0_client_credentials" "open_public_test" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.open_public_test.client_id
}

resource "auth0_client_credentials" "now_sh" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.now_sh[count.index].client_id
  count                 = var.env_name == "test" ? 1 : 0
}

resource "auth0_client_credentials" "learningpath_frontend" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.learningpath_frontend.client_id
}

resource "auth0_client_credentials" "cerpus" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.cerpus[count.index].client_id
  count                 = contains(["staging", "prod"], var.env_name) ? 1 : 0
}

resource "auth0_client_credentials" "tv2" {
  authentication_method = "client_secret_post"
  client_id             = auth0_client.tv2[count.index].client_id
  count                 = var.env_name == "prod" ? 1 : 0
}
