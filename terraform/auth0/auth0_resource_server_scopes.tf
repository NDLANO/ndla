resource "auth0_resource_server_scopes" "ndla_system_auth" {
  resource_server_identifier = auth0_resource_server.ndla_system_auth.identifier
  scopes {
    description = "Access to advanced AI features"
    name        = "ai:access"
  }
  scopes {
    description = "Access to be set as responsible for concept"
    name        = "concept:responsible"
  }
  scopes {
    description = "Access to be set as responsible for draft"
    name        = "drafts:responsible"
  }
  scopes {
    description = "Access to create and edit frontpage and about-NDLA menu"
    name        = "frontpage:admin"
  }
  scopes {
    description = "Access to create and edit subject pages"
    name        = "frontpage:write"
  }
  scopes {
    description = "Access to publish a draft article"
    name        = "drafts:publish"
  }
  scopes {
    description = "Access to publish articles to article-api via draft-api"
    name        = "articles:publish"
  }
  scopes {
    description = "Admin access in draft-api // TO BE REMOVED"
    name        = "drafts:admin"
  }
  scopes {
    description = "Admin access to audio-api"
    name        = "audio:admin"
  }
  scopes {
    description = "Admin access to concept-api"
    name        = "concept:admin"
  }
  scopes {
    description = "Admin access to h5p"
    name        = "edlib:superadmin"
  }
  scopes {
    description = "Admin access to learningpath-api"
    name        = "learningpath:admin"
  }
  scopes {
    description = "Admin access to taxonomy-api"
    name        = "taxonomy:admin"
  }
  scopes {
    description = "HTML-editor access in editorial-frontend"
    name        = "drafts:html"
  }
  scopes {
    description = "Publish access to learningpath-api"
    name        = "learningpath:publish"
  }
  scopes {
    description = "Read access to article-api (internal endpoints)"
    name        = "articles:read"
  }
  scopes {
    description = "Write access to article-api (internal endpoints)"
    name        = "articles:write"
  }
  scopes {
    description = "Write access to audio-api"
    name        = "audio:write"
  }
  scopes {
    description = "Write access to concept-api"
    name        = "concept:write"
  }
  scopes {
    description = "Write access to draft-api"
    name        = "drafts:write"
  }
  scopes {
    description = "Write access to image-api"
    name        = "images:write"
  }
  scopes {
    description = "Batch write access to image-api"
    name        = "images:batch"
  }
  scopes {
    description = "Write access to learningpath-api"
    name        = "learningpath:write"
  }
  scopes {
    description = "Write access to taxonomy-api"
    name        = "taxonomy:write"
  }
}
