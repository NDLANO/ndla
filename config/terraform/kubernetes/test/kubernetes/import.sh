#!/bin/bash

# Import shared certifiate in default namespace
terraform import -provider kubectl "module.kubernetes.kubectl_manifest.shared-certificate" "certmanager.k8s.io/v1//Certificate//ndla-ingress-ndla-ingress-nginx-certificate//default"
