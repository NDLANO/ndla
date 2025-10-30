locals {
  test_robots_txt = <<-EOF
User-agent: *
Disallow: /
EOF
  prod_robots_txt = <<-EOF
User-agent: *
Disallow: /
Allow: /image-api/raw/*
EOF

  robots_txt = {
    test    = local.test_robots_txt
    staging = local.test_robots_txt
    prod    = local.prod_robots_txt
  }[local.lookup_env]
}

resource "kubectl_manifest" "robots-termination-plugin" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = "robots-txt-termination"
      namespace = local.service_namespace
    }
    plugin = "request-termination"
    config = {
      status_code  = 200
      content_type = "text/plain"
      body         = local.robots_txt
    }
  })
}
