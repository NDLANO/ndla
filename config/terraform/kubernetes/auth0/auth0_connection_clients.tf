resource "auth0_connection_clients" "google_oauth2" {
  connection_id = auth0_connection.google_oauth2.id
  enabled_clients = compact([
    auth0_client.content_import.client_id,
    auth0_client.article_publish.client_id,
    auth0_client.management_client.client_id,
    auth0_client.ndla.client_id,
    auth0_client.open_public_test.client_id,
    auth0_client.test_client.client_id,
    auth0_client.learningpath_frontend.client_id,
    auth0_client.editorial_frontend.client_id,
    auth0_client.default_app.client_id,
    auth0_client.zendesk.client_id,
    try(auth0_client.now_sh[0].client_id, null),
    try(auth0_client.cerpus[0].client_id, null),
    try(auth0_client.tv2[0].client_id, null)
  ])
}

resource "auth0_connection_clients" "facebook" {
  connection_id   = auth0_connection.facebook.id
  enabled_clients = []
}

resource "auth0_connection_clients" "username_password_authentication" {
  connection_id = auth0_connection.username_password_authentication.id
  enabled_clients = {
    test    = compact([auth0_client.content_import.client_id, auth0_client.article_publish.client_id, auth0_client.management_client.client_id, auth0_client.ndla.client_id, try(auth0_client.now_sh[0].client_id, null), auth0_client.open_public_test.client_id, auth0_client.test_client.client_id, auth0_client.zendesk.client_id, auth0_client.learningpath_frontend.client_id, auth0_client.editorial_frontend.client_id, auth0_client.default_app.client_id])
    staging = compact([auth0_client.content_import.client_id, auth0_client.article_publish.client_id, auth0_client.management_client.client_id, auth0_client.ndla.client_id, try(auth0_client.now_sh[0].client_id, null), auth0_client.open_public_test.client_id, auth0_client.test_client.client_id, auth0_client.zendesk.client_id, auth0_client.learningpath_frontend.client_id, auth0_client.editorial_frontend.client_id, auth0_client.default_app.client_id])
    prod    = []
  }[var.env_name]
}
