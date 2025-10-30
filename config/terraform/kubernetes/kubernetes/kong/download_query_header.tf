locals {
  download_query_flag_lua = <<-EOF
local q = kong.request.get_query_arg("download") or ngx.var.arg_download
if q == "true" then
  kong.ctx.shared._add_download_header = true
end
EOF

  download_header_lua = <<-EOF
if kong.ctx.shared._add_download_header then
  kong.response.set_header("Content-Disposition", "attachment")
end
EOF
}

resource "kubectl_manifest" "prefunc_download_flag" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = "flag-download-query"
      namespace = local.service_namespace
    }
    plugin = "pre-function"
    config = {
      access = [local.download_query_flag_lua]
    }
  })
}

resource "kubectl_manifest" "postfunc_download_header" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = "add-download-header"
      namespace = local.service_namespace
    }
    plugin = "post-function"
    config = {
      header_filter = [local.download_header_lua]
    }
  })
}
