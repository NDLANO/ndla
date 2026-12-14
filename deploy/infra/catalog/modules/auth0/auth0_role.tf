resource "auth0_role" "ai_users" {
  description = "Collection of permissions to give access to AI-features in ed"
  name        = "ai-users"
}

resource "auth0_role" "image_batch_users" {
  description = "Collection of permissions to give access to batch image operations in ed"
  name        = "image-batch-users"
}

resource "auth0_role" "editors" {
  description = "Collection of permissions for the Editor role"
  name        = "editors"
}

resource "auth0_role" "knowit" {
  description = "Collection of permissions for the Knowit role"
  name        = "knowit"
}

resource "auth0_role" "admins" {
  description = "Collection of permissions for the Admin role"
  name        = "admins"
}

resource "auth0_role" "edlib_admin" {
  description = "Collection of permissions for the H5P superadmin role"
  name        = "edlib-admin"
}

resource "auth0_role" "testusers" {
  description = "Collection of permissions for the Testuser role"
  name        = "testusers"
}

resource "auth0_role" "bouvet" {
  description = "Collection of permissions for the Bouvet role"
  name        = "bouvet"
}

resource "auth0_role" "advisers" {
  description = "Collection of permissions for the Adviser role"
  name        = "advisers"
}

resource "auth0_role" "publishers" {
  description = "Collection of permissions for the Publisher role"
  name        = "publishers"
}

resource "auth0_role" "evry" {
  description = "Collection of permissions for the Evry role"
  name        = "evry"
}

resource "auth0_role" "cerpus" {
  description = "Collection of permissions for the Cerpus role"
  name        = "cerpus"
}
