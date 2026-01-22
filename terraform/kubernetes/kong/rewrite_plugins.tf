resource "kubectl_manifest" "om_ndla_xml_rewrite_plugin" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = "om-ndla-xml-rewrite"
      namespace = local.service_namespace
    }
    plugin = "request-transformer"
    config = {
      replace = {
        uri = "/article-api/v2/articles/$(uri_captures[1])/rss.xml"
      }
    }
  })
}
