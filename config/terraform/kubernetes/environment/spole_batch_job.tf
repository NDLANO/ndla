# Bucket for spoling
// TODO: s3 bucket
//resource "aws_s3_bucket" "spolebucket" {
//  bucket = "${var.env_name}-spoling.ndla"
//  acl = "public-read"
//
//  policy = <<POLICY
//{
//    "Version": "2012-10-17",
//    "Id": "S3SpolePolicy",
//    "Statement": [
//        {
//            "Sid": "IPAllow",
//            "Effect": "Allow",
//            "Principal": "*",
//            "Action": "s3:Get*",
//            "Resource": "arn:aws:s3:::${var.env_name}-spoling.ndla/*"
//        }
//    ]
//}
//POLICY
//
//  tags {
//    Customer = "NDLA"
//    Name = "${var.env_name}-spoling.ndla"
//  }
//}

