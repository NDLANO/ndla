resource "auth0_role_permissions" "ai_users" {
  role_id = auth0_role.ai_users.id
  permissions {
    name                       = "ai:access"
    resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
  }
}

resource "auth0_role_permissions" "image_batch_users" {
  role_id = auth0_role.image_batch_users.id
  permissions {
    name                       = "images:batch"
    resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
  }
}

resource "auth0_role_permissions" "knowit" {
  role_id = auth0_role.knowit.id
  dynamic "permissions" {
    for_each = {
      test = [
        "ai:access",
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "edlib:superadmin",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      staging = [
        "ai:access",
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "edlib:superadmin",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      prod = [
        "articles:write",
        "concept:write",
        "drafts:html",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:write",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
    }[var.env_name]
    content {
      name                       = permissions.value
      resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
    }
  }
}

resource "auth0_role_permissions" "edlib_admin" {
  role_id = auth0_role.edlib_admin.id
  permissions {
    name                       = "edlib:superadmin"
    resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
  }
}

resource "auth0_role_permissions" "cerpus" {
  role_id = auth0_role.cerpus.id
  dynamic "permissions" {
    for_each = {
      test = [
        "ai:access",
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "edlib:superadmin",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      staging = [
        "ai:access",
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "edlib:superadmin",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      prod = [
        "articles:write",
        "concept:write",
        "drafts:html",
        "drafts:write",
        "edlib:superadmin",
        "frontpage:admin",
        "frontpage:write",
        "images:write",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
    }[var.env_name]
    content {
      name                       = permissions.value
      resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
    }
  }
}

resource "auth0_role_permissions" "bouvet" {
  role_id = auth0_role.bouvet.id
  dynamic "permissions" {
    for_each = {
      test = [
        "ai:access",
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      staging = [
        "ai:access",
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:write",
        "drafts:responsible",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      prod = [
        "concept:write",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:write",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
    }[var.env_name]
    content {
      name                       = permissions.value
      resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
    }
  }
}

resource "auth0_role_permissions" "testusers" {
  role_id = auth0_role.testusers.id
  dynamic "permissions" {
    for_each = {
      test = [
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      staging = [
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      prod = [
        "articles:read",
        "drafts:html",
      ]
    }[var.env_name]
    content {
      name                       = permissions.value
      resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
    }
  }
}

resource "auth0_role_permissions" "editors" {
  role_id = auth0_role.editors.id
  dynamic "permissions" {
    for_each = {
      test = [
        "articles:write",
        "audio:write",
        "concept:responsible",
        "concept:write",
        "drafts:responsible",
        "drafts:write",
        "frontpage:write",
        "images:write",
        "learningpath:write",
        "taxonomy:write",
      ]
      staging = [
        "articles:write",
        "audio:write",
        "concept:responsible",
        "concept:write",
        "drafts:responsible",
        "drafts:write",
        "frontpage:write",
        "images:write",
        "learningpath:write",
        "taxonomy:write",
      ]
      prod = [
        "articles:write",
        "audio:write",
        "concept:responsible",
        "concept:write",
        "drafts:responsible",
        "drafts:write",
        "frontpage:write",
        "images:write",
        "learningpath:write",
        "taxonomy:write",
      ]
    }[var.env_name]
    content {
      name                       = permissions.value
      resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
    }
  }
}

resource "auth0_role_permissions" "advisers" {
  role_id = auth0_role.advisers.id
  dynamic "permissions" {
    for_each = {
      test = [
        "articles:write",
        "audio:write",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:write",
        "images:batch",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      staging = [
        "articles:write",
        "audio:write",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      prod = [
        "articles:write",
        "audio:write",
        "concept:responsible",
        "concept:write",
        "drafts:html",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
    }[var.env_name]
    content {
      name                       = permissions.value
      resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
    }
  }
}

resource "auth0_role_permissions" "admins" {
  role_id = auth0_role.admins.id
  dynamic "permissions" {
    for_each = {
      test = [
        "ai:access",
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      staging = [
        "ai:access",
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      prod = [
        "ai:access",
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
    }[var.env_name]
    content {
      name                       = permissions.value
      resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
    }
  }
}

resource "auth0_role_permissions" "evry" {
  role_id = auth0_role.evry.id
  dynamic "permissions" {
    for_each = {
      test = [
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      staging = [
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:batch",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      prod = [
        "concept:write",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
    }[var.env_name]
    content {
      name                       = permissions.value
      resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
    }
  }
}

resource "auth0_role_permissions" "publishers" {
  role_id = auth0_role.publishers.id
  dynamic "permissions" {
    for_each = {
      test = [
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:write",
        "images:batch",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      staging = [
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:write",
        "images:batch",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
      prod = [
        "articles:write",
        "audio:admin",
        "audio:write",
        "concept:admin",
        "concept:responsible",
        "concept:write",
        "drafts:admin",
        "drafts:html",
        "drafts:publish",
        "drafts:responsible",
        "drafts:write",
        "frontpage:admin",
        "frontpage:write",
        "images:write",
        "learningpath:admin",
        "learningpath:publish",
        "learningpath:write",
        "taxonomy:admin",
        "taxonomy:write",
      ]
    }[var.env_name]
    content {
      name                       = permissions.value
      resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
    }
  }
}
