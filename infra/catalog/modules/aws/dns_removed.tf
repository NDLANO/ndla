removed {
  from = aws_route53_delegation_set.main
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_kms_key.hosted_zone_kms_key
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_route53_zone.env-ndla-no
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_route53_key_signing_key.hosted_zone_key_signing_key
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_route53_hosted_zone_dnssec.hosted_zone_dnssec
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_route53_record.grafana-env-ndla-no
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_route53_record.auth0_login_domain
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.prod_dns
  lifecycle {
    destroy = false
  }
}
