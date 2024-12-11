resource "kubernetes_ingress_v1" "nodebb-ingress" {
  count = 1
  metadata {
    name = "nodebb-ndla-ingress-ndla-ingress-nginx"
    annotations = {
      "helm.sh/resource-policy"                             = "keep"
      "nginx.ingress.kubernetes.io/auth-type"               = "basic"
      "nginx.ingress.kubernetes.io/auth-secret"             = "nodebb-auth"
      "nginx.ingress.kubernetes.io/auth-realm"              = "Authentication Required - Check 1password"
      "kubernetes.io/ingress.class"                         = "nginx"
      "nginx.ingress.kubernetes.io/rewrite-target"          = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"         = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number"    = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"       = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"             = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/affinity"                = "cookie"
      "nginx.ingress.kubernetes.io/session-cookie-samesite" = "Lax"
      "nginx.ingress.kubernetes.io/session-cookie-name"     = "nodebb-ingress-session"
      "nginx.ingress.kubernetes.io/session-cookie-expires"  = "172800"
      "nginx.ingress.kubernetes.io/session-cookie-max-age"  = "172800"
      "nginx.ingress.kubernetes.io/configuration-snippet"   = <<EOF
proxy_set_header X-Real-IP $remote_addr;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_set_header X-Forwarded-Proto $scheme;
proxy_set_header Host $http_host;
proxy_set_header X-NginX-Proxy true;

proxy_set_header Upgrade $http_upgrade;
proxy_set_header Connection "upgrade";

location /api {
  set $proxy_upstream_name "default-nodebb-80";
  set $proxy_host          $proxy_upstream_name;
  auth_basic off;
  proxy_pass http://upstream_balancer;
}
location /assets {
  set $proxy_upstream_name "default-nodebb-80";
  set $proxy_host          $proxy_upstream_name;
  auth_basic off;
  proxy_pass http://upstream_balancer;
}
EOF
    }
  }

  spec {
    tls {
      hosts       = ["grupper.${local.cert_base_domain_name}"]
      secret_name = local.cert_secret_name
    }
    rule {
      host = "grupper.${local.cert_base_domain_name}"
      http {
        path {
          path      = "/"
          path_type = "Prefix"
          backend {
            service {
              name = "nodebb"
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

resource "kubernetes_ingress_v1" "nodebb-ingress-2" {
  count = 1
  metadata {
    name = "nodebb"
    annotations = {
      "helm.sh/resource-policy"                             = "keep"
      "nginx.ingress.kubernetes.io/auth-type"               = "basic"
      "nginx.ingress.kubernetes.io/auth-secret"             = "nodebb-auth"
      "nginx.ingress.kubernetes.io/auth-realm"              = "Authentication Required - Check 1password"
      "nginx.ingress.kubernetes.io/rewrite-target"          = "/"
      "nginx.ingress.kubernetes.io/proxy-body-size"         = "0"
      "nginx.ingress.kubernetes.io/proxy-buffers-number"    = "8"
      "nginx.ingress.kubernetes.io/proxy-buffer-size"       = "16k"
      "nginx.ingress.kubernetes.io/ssl-ciphers"             = "ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384:DHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256:ECDHE-ECDSA-AES128-SHA:ECDHE-RSA-AES128-SHA:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES256-SHA:ECDHE-RSA-AES256-SHA:DHE-RSA-AES128-SHA256:DHE-RSA-AES256-SHA256:AES128-GCM-SHA256:AES256-GCM-SHA384:AES128-SHA256:AES256-SHA256:AES128-SHA:AES256-SHA:DES-CBC3-SHA"
      "nginx.ingress.kubernetes.io/affinity"                = "cookie"
      "nginx.ingress.kubernetes.io/session-cookie-samesite" = "Lax"
      "nginx.ingress.kubernetes.io/session-cookie-name"     = "nodebb-ingress-session"
      "nginx.ingress.kubernetes.io/session-cookie-expires"  = "172800"
      "nginx.ingress.kubernetes.io/session-cookie-max-age"  = "172800"
      "nginx.ingress.kubernetes.io/configuration-snippet"   = <<EOF
proxy_set_header X-Real-IP $remote_addr;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_set_header X-Forwarded-Proto $scheme;
proxy_set_header Host $http_host;
proxy_set_header X-NginX-Proxy true;

proxy_set_header Upgrade $http_upgrade;
proxy_set_header Connection "upgrade";

location /api {
  set $proxy_upstream_name "default-nodebb-80";
  set $proxy_host          $proxy_upstream_name;
  auth_basic off;
  proxy_pass http://upstream_balancer;
}
location /assets {
  set $proxy_upstream_name "default-nodebb-80";
  set $proxy_host          $proxy_upstream_name;
  auth_basic off;
  proxy_pass http://upstream_balancer;
}
EOF
    }
  }

  spec {
    ingress_class_name = "main-nginx"
    tls {
      hosts       = ["grupper.${local.cert_base_domain_name}"]
      secret_name = local.cert_secret_name
    }
    rule {
      host = "grupper.${local.cert_base_domain_name}"
      http {
        path {
          path      = "/"
          path_type = "Prefix"
          backend {
            service {
              name = "nodebb"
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
