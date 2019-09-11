resource "aws_route53_zone" "ndlap4-ndla-no" {
  name              = "ndlap4.ndla.no"
  delegation_set_id = var.delegation_set_id
  comment           = "ndlap4.ndla.no"
  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = "ndlap4.ndla.no"
  }
}

resource "aws_route53_record" "dns-2009-arkiv-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "2009.arkiv.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "dns-2014-arkiv-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "2014.arkiv.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "dns-2013-arkiv-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "2013.arkiv.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "dns-2012-arkiv-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "2012.arkiv.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "dns-2011-arkiv-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "2011.arkiv.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "dns-2010-arkiv-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "2010.arkiv.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "arkiv-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "arkiv.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ndlap4worker07v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4worker07v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.52"]
}

resource "aws_route53_record" "ndlap4worker06v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4worker06v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.162"]
}

resource "aws_route53_record" "ndlap4worker05v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4worker05v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.161"]
}

resource "aws_route53_record" "ndlap4worker04v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4worker04v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.63"]
}

resource "aws_route53_record" "ndlap4worker13v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4worker13v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.169"]
}

resource "aws_route53_record" "ndlat4vhosts03v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4vhosts03v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.154"]
}

resource "aws_route53_record" "ndlap4worker03v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4worker03v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.58"]
}

resource "aws_route53_record" "ndlat4purity02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4purity02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.2.150"]
}

resource "aws_route53_record" "ndlap4arkiv02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4arkiv02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.175"]
}

resource "aws_route53_record" "ndlat4vhosts02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4vhosts02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.153"]
}

resource "aws_route53_record" "ndlat4topics02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4topics02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.143"]
}

resource "aws_route53_record" "ndlas4worker02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4worker02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.5"]
}

resource "aws_route53_record" "ndlap4worker02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4worker02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.168"]
}

resource "aws_route53_record" "ndlat4cm02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4cm02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.156"]
}

resource "aws_route53_record" "ndlap4samskrive02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4samskrive02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.160"]
}

resource "aws_route53_record" "ndlap4memcache02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4memcache02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.171"]
}

resource "aws_route53_record" "ndlap4frontend02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4frontend02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.79"]
}

resource "aws_route53_record" "ndlas4revproxy01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4revproxy01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.167.100"]
}

resource "aws_route53_record" "ndlap4revproxy01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4revproxy01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.83"]
}

resource "aws_route53_record" "ndlap4arkiv01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4arkiv01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.75"]
}

resource "aws_route53_record" "ndlas4delingnygiv01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4delingnygiv01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.12"]
}

resource "aws_route53_record" "ndlap4delingnygiv01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4delingnygiv01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.104"]
}

resource "aws_route53_record" "ndlap4cpanelhost01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4cpanelhost01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "ndlap4bambooagent01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4bambooagent01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.83"]
}

resource "aws_route53_record" "ndlap4bamboodbsyncagent01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4bamboodbsyncagent01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.51"]
}

resource "aws_route53_record" "ndlap4knowit01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4knowit01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.71"]
}

resource "aws_route53_record" "ndlat4vhosts01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4vhosts01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.190"]
}

resource "aws_route53_record" "ndlat4kurs01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4kurs01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.170"]
}

resource "aws_route53_record" "ndlat4topics01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4topics01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.142"]
}

resource "aws_route53_record" "ndlas4topics01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4topics01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.13"]
}

resource "aws_route53_record" "ndlap4topics01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4topics01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.62"]
}

resource "aws_route53_record" "ndlas4solr01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4solr01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.14"]
}

resource "aws_route53_record" "ndlap4solr01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4solr01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.61"]
}

resource "aws_route53_record" "ndlas4worker01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4worker01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.4"]
}

resource "aws_route53_record" "ndlap4worker01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4worker01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.167"]
}

resource "aws_route53_record" "ndlat4pakker01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4pakker01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.2.131"]
}

resource "aws_route53_record" "ndlap4pakker01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4pakker01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.60"]
}

resource "aws_route53_record" "ndlat4crusher01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4crusher01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.2.157"]
}

resource "aws_route53_record" "ndlap4backup01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4backup01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.101"]
}

resource "aws_route53_record" "ndlap4ftp01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4ftp01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.77"]
}

resource "aws_route53_record" "ndlap4dump01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4dump01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.73"]
}

resource "aws_route53_record" "ndlas4grep01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4grep01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.15"]
}

resource "aws_route53_record" "ndlap4grep01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4grep01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.173"]
}

resource "aws_route53_record" "ndlap4bamboo01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4bamboo01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.82"]
}

resource "aws_route53_record" "ndlap4munin01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4munin01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.105"]
}

resource "aws_route53_record" "ndlap4khan01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4khan01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.176"]
}

resource "aws_route53_record" "ndlaprodadm01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlaprodadm01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.86"]
}

resource "aws_route53_record" "ndlap4prodadm01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4prodadm01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.86"]
}

resource "aws_route53_record" "ndlat4cm01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4cm01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.155"]
}

resource "aws_route53_record" "ndlas4cm01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4cm01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.167.98"]
}

resource "aws_route53_record" "ndas4cm01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndas4cm01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.167.98"]
}

resource "aws_route53_record" "ndlap4cm01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4cm01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.93"]
}

resource "aws_route53_record" "ndlap4stream01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4stream01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.85"]
}

resource "aws_route53_record" "ndlap4redmysql01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4redmysql01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.54"]
}

resource "aws_route53_record" "ndlas4mysql01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4mysql01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.8"]
}

resource "aws_route53_record" "ndlap4mysql01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4mysql01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.177"]
}

resource "aws_route53_record" "ndlas4postgresql01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4postgresql01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.9"]
}

resource "aws_route53_record" "ndlap4postgresql01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4postgresql01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.174"]
}

resource "aws_route53_record" "ndlap4bruk01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4bruk01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.165"]
}

resource "aws_route53_record" "ndlap4feedback01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4feedback01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.166"]
}

resource "aws_route53_record" "ndlap4api01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4api01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.163"]
}

resource "aws_route53_record" "ndlap4auth01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4auth01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.164"]
}

resource "aws_route53_record" "ndlap4samskrive01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4samskrive01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.64"]
}

resource "aws_route53_record" "ndlap4relate01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4relate01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.66"]
}

resource "aws_route53_record" "ndlas4wfile01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4wfile01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.6"]
}

resource "aws_route53_record" "ndlap4wfile01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4wfile01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.59"]
}

resource "aws_route53_record" "ndlas4memcache01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4memcache01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.10"]
}

resource "aws_route53_record" "ndlap4memcache01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4memcache01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.170"]
}

resource "aws_route53_record" "ndlap4relatefrontend01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4relatefrontend01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.65"]
}

resource "aws_route53_record" "ndlas4frontend01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4frontend01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.167.101"]
}

resource "aws_route53_record" "ndlap4frontend01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4frontend01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.78"]
}

resource "aws_route53_record" "ndlas4red01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4red01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.7"]
}

resource "aws_route53_record" "ndlap4red01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4red01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.102"]
}

resource "aws_route53_record" "ndlat4jira01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlat4jira01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.141"]
}

resource "aws_route53_record" "ndlap4jira01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4jira01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.103"]
}

resource "aws_route53_record" "ndlas4minndla01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlas4minndla01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.3.11"]
}

resource "aws_route53_record" "ndlap4minndla01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4minndla01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.172"]
}

resource "aws_route53_record" "ndlap4icinga01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4icinga01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.106"]
}

resource "aws_route53_record" "ndlap4redmysqlreplica01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4redmysqlreplica01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.55"]
}

resource "aws_route53_record" "vhosts-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "vhosts.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlat4vhosts01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "fyr-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "fyr.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "min-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "min.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mycurriculum-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mycurriculum.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlat4topics01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "cm-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "cm.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlat4cm01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "feedback-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "feedback.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "auth-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "auth.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "search-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "search.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "deling-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "deling.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "relate-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "relate.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "red-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "red.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "sync-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "sync.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlat4cm01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "admin-topic-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "admin.topic.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["topic.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "api-topic-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "api.topic.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["topic.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "topic-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "topic.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlat4topics01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "fyrd7-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "fyrd7.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "delingd7-test-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "delingd7.test.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "kurs-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "kurs.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-fyr-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-fyr.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "fyr-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "fyr.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "solr-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "solr.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "alerter-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "alerter.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "600"
  records = ["frontend1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-relatendlano-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-relatendlano.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "kurs-test-ndlap4-ndla-no-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "kurs.test.ndlap4.ndla.no.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test.ndlap4.ndla.no."]
}

resource "aws_route53_record" "munin-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "munin.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4munin01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-admin-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-admin.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "admin-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "admin.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4prodadm01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-min-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-min.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "min-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "min.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mycurriculum-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mycurriculum.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "cm-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "cm.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cm01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "stream-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "stream.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4stream01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "geo-hotel-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "geo.hotel.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "bruk-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "bruk.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "trafikk-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "trafikk.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-feedback-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-feedback.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "feedback-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "feedback.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "api-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "api.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "wiki-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "wiki.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-auth-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-auth.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "auth-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "auth.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-search-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-search.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "search-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "search.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "bug-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "bug.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-deling-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-deling.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "deling-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "deling.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-samskrive-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-samskrive.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "samskrive-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "samskrive.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "relate-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "relate.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "store-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "store.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "skole-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "skole.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "crowd-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "crowd.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-confluence-prod-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-confluence-prod.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-crowd-prod-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-crowd-prod.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-jira-prod-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-jira-prod.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "cm-backend-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "cm-backend.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["cm.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mysql-red-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "mysql-red.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4mysql01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "red-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "red.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "sync-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "sync.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["cm.ndlap4.ndla.no."]
}

resource "aws_route53_record" "static-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "static.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "admin-topic-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "admin.topic.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "api-topic-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "api.topic.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["admin.topic.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ontopia-topic-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ontopia.topic.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "trac-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "trac.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4prodadm01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080b-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ontopia-8080b.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "icinga-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "icinga.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4icinga01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ndlap4mysql01v-replica-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4mysql01v-replica.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.53"]
}

resource "aws_route53_record" "worker7-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "worker7.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4worker07v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "worker6-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "worker6.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4worker06v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "worker5-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "worker5.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4worker05v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "worker4-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "worker4.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4worker04v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "worker3-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "worker3.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4worker03v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "worker13-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "worker13.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4worker13v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "worker2-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "worker2.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4worker02v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "om2-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "om2.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "frontend2-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "frontend2.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4frontend02v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "revproxy1-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "revproxy1.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4revproxy01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "cpanelhost1-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "cpanelhost1.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4cpanelhost01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "worker1-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "worker1.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4worker01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "wfile1-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "wfile1.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4wfile01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "frontend1-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "frontend1.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4frontend01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ontopia-8080.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ontopia-8050-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ontopia-8050.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = [
    "146.192.239.78",
    "146.192.239.79",
  ]
}
