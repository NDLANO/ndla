locals {
  learningpath_frontend_hosts = compact([
    local.host_helpers.learningpathfrontend,
    local.host_helpers.learningpathfrontendfriendly,
    local.host_helpers.learningpathfrontend_new,
    local.host_helpers.learningpathfrontendfriendly_new,
  ])


  learningpath_no_cache_config = <<EOF
set $proxy_upstream_name "default-learningpath-frontend-80";
set $proxy_host          $proxy_upstream_name;
proxy_cache off;
proxy_pass http://upstream_balancer;

EOF


}

resource "kubernetes_ingress_v1" "learningpath-frontend-ingress" {
  count = 1
  metadata {
    name = "learningpath-frontend-ingress"
    annotations = {
      "helm.sh/resource-policy"                          = "keep"
      "kubernetes.io/ingress.class"                      = "nginx"
      "nginx.ingress.kubernetes.io/rewrite-target"       = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"      = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number" = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"    = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"          = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/proxy-buffering"      = "on"
      "nginx.ingress.kubernetes.io/server-snippet"       = <<EOF

${local.nginx_compression_settings}

add_header X-Cache-Status $upstream_cache_status;

proxy_cache_valid 200 302 301  3m;
proxy_cache_valid 404         30s;

proxy_cache shared_frontend_cache;

proxy_cache_key "$proxy_host$uri$is_args$args";
proxy_cache_lock on;
proxy_cache_use_stale error invalid_header timeout updating;
proxy_cache_bypass  $http_cache_control;
EOF

      "nginx.ingress.kubernetes.io/configuration-snippet" = <<EOF
location ~ /minside { ${local.learningpath_no_cache_config} }
location ~ ^/lti/[0-9a-zA-Z]+/step/[0-9a-zA-Z]+$ { ${local.learningpath_no_cache_config} }
location ~ ^/lti/[0-9a-zA-Z]+/step/new$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/[0-9a-zA-Z]+/edit$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/[0-9a-zA-Z]+/step/[0-9a-zA-Z]+/edit$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/[0-9a-zA-Z]+/step/new$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/[0-9a-zA-Z]+/step/sort$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/new$ { ${local.learningpath_no_cache_config} }
location ~ /pinterest-proxy/ { ${local.learningpath_no_cache_config} }
location ~ /login/silent-callback { ${local.learningpath_no_cache_config} }
EOF
    }
  }

  spec {
    tls {
      hosts       = local.learningpath_frontend_hosts
      secret_name = local.cert_secret_name
    }

    dynamic "rule" {
      for_each = local.learningpath_frontend_hosts
      content {
        host = rule.value
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "learningpath-frontend"
                port {
                  number = 80
                }
              }
            }
          }
        }
      }
    }
  }
}

resource "kubernetes_ingress_v1" "learningpath-frontend-ingress-2" {
  metadata {
    name = "learningpath-frontend"
    annotations = {
      "nginx.ingress.kubernetes.io/rewrite-target"       = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"      = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number" = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"    = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"          = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/proxy-buffering"      = "on"
      "nginx.ingress.kubernetes.io/server-snippet"       = <<EOF

${local.nginx_compression_settings}

add_header X-Cache-Status $upstream_cache_status;

proxy_cache_valid 200 302 301  3m;
proxy_cache_valid 404         30s;

proxy_cache shared_frontend_cache;

proxy_cache_key "$proxy_host$uri$is_args$args";
proxy_cache_lock on;
proxy_cache_use_stale error invalid_header timeout updating;
proxy_cache_bypass  $http_cache_control;
EOF

      "nginx.ingress.kubernetes.io/configuration-snippet" = <<EOF
location ~ /minside { ${local.learningpath_no_cache_config} }
location ~ ^/lti/[0-9a-zA-Z]+/step/[0-9a-zA-Z]+$ { ${local.learningpath_no_cache_config} }
location ~ ^/lti/[0-9a-zA-Z]+/step/new$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/[0-9a-zA-Z]+/edit$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/[0-9a-zA-Z]+/step/[0-9a-zA-Z]+/edit$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/[0-9a-zA-Z]+/step/new$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/[0-9a-zA-Z]+/step/sort$ { ${local.learningpath_no_cache_config} }
location ~ ^/learningpaths/new$ { ${local.learningpath_no_cache_config} }
location ~ /pinterest-proxy/ { ${local.learningpath_no_cache_config} }
location ~ /login/silent-callback { ${local.learningpath_no_cache_config} }
EOF
    }
  }

  spec {
    ingress_class_name = "main-nginx"
    tls {
      hosts       = local.learningpath_frontend_hosts
      secret_name = local.cert_secret_name
    }

    dynamic "rule" {
      for_each = local.learningpath_frontend_hosts
      content {
        host = rule.value
        http {
          path {
            path      = "/"
            path_type = "Prefix"
            backend {
              service {
                name = "learningpath-frontend"
                port {
                  number = 80
                }
              }
            }
          }
        }
      }
    }
  }
}
