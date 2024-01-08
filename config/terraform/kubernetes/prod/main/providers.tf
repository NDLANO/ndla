provider "aws" {
  region = "eu-west-1"
}

// us-east-1 provider needed to create certificates since CloudFront requires certs to be located in this region
provider "aws" {
  alias  = "virginia"
  region = "us-east-1"
}
