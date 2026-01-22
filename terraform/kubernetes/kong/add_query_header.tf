locals {
  mark_queries_with_header_lua_script = <<-EOF
local q = kong.request.get_raw_query()
if q and #q > 0 then
  ngx.req.set_header("X-Has-Query", "true")
else
  ngx.req.clear_header("X-Has-Query")
end
EOF
}

resource "kubectl_manifest" "mark-queries-with-header" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongClusterPlugin"
    metadata = {
      name = "mark-queries-with-header"
      labels = {
        global = "true"
      }
      annotations = {
        "kubernetes.io/ingress.class" = "kong"
      }
    }
    config = {
      rewrite = [local.mark_queries_with_header_lua_script]
    }
    plugin = "pre-function"
  })
}
