locals {
  dashboard_body = {
    widgets = [
      {
        type = "metric"
        x = 0
        y = 0
        width = 12
        height = 6
        properties = {
          view = "timeSeries"
          #stacked = 0
          stat = "Sum"
          region = "eu-central-1"
          metrics = "${list(
            list("AWS/ELB","RequestCount","LoadBalancerName","${var.env_name}-api-gateway"),
            list(".",".",".","${var.env_name}-listing-frontend"),
            list(".",".",".","${var.env_name}-ndla-frontend"),
            list(".",".",".","${var.env_name}-proxy"),
            list(".",".",".","${var.env_name}-editorial-frontend"),
            list(".",".",".","${var.env_name}-learningpath-frontend")
          )}"
        }
      },
      {
        type = "metric"
        x = 0
        y = 6
        width = 24
        height = 6
        properties = {
          view = "singleValue"
          region = "eu-central-1"
          metrics = "${list(
            list("AWS/EC2","CPUUtilization","AutoScalingGroupName","${var.env_name}-api-gateway"),
            list(".",".",".","${var.env_name}-article-api"),
            list(".",".",".","${var.env_name}-article-converter"),
            list(".",".",".","${var.env_name}-article-import"),
            list(".",".",".","${var.env_name}-audio-api"),
            list(".",".",".","${var.env_name}-draft-api"),
            list(".",".",".","${var.env_name}-editorial-frontend"),
            list(".",".",".","${var.env_name}-frontpage-api"),
            list(".",".",".","${var.env_name}-graphql-api"),
            list(".",".",".","${var.env_name}-image-api"),
            list(".",".",".","${var.env_name}-learningpath-api"),
            list(".",".",".","${var.env_name}-learningpath-frontend"),
            list(".",".",".","${var.env_name}-listing-api"),
            list(".",".",".","${var.env_name}-listing-frontend"),
            list(".",".",".","${var.env_name}-ndla-frontend"),
            list(".",".",".","${var.env_name}-oembed-proxy"),
            list(".",".",".","${var.env_name}-search-api"),
            list(".",".",".","${var.env_name}-proxy")
          )}"
        }
      },
      {
        type = "metric"
        x = 12
        y = 0
        width = 6
        height = 6
        properties = {
          view = "timeSeries"
          #stacked = 0
          region = "eu-central-1"
          period = 300
          metrics = "${list(
            list("AWS/ELB","Latency","LoadBalancerName","${var.env_name}-api-gateway"),
            list(".",".",".","${var.env_name}-article-api"),
            list(".",".",".","${var.env_name}-article-converter"),
            list(".",".",".","${var.env_name}-article-import"),
            list(".",".",".","${var.env_name}-audio-api"),
            list(".",".",".","${var.env_name}-draft-api"),
            list(".",".",".","${var.env_name}-editorial-frontend"),
            list(".",".",".","${var.env_name}-frontpage-api"),
            list(".",".",".","${var.env_name}-graphql-api"),
            list(".",".",".","${var.env_name}-image-api"),
            list(".",".",".","${var.env_name}-learningpath-api"),
            list(".",".",".","${var.env_name}-learningpath-frontend"),
            list(".",".",".","${var.env_name}-listing-api"),
            list(".",".",".","${var.env_name}-listing-frontend"),
            list(".",".",".","${var.env_name}-ndla-frontend"),
            list(".",".",".","${var.env_name}-oembed-proxy"),
            list(".",".",".","${var.env_name}-search-api"),
            list(".",".",".","${var.env_name}-proxy")
          )}"
        }
      },
      {
        type = "metric"
        x = 18
        y = 0
        width = 6
        height = 6
        properties = {
          view = "timeSeries"
          #stacked = 1
          region = "eu-central-1"
          period = 300
          metrics = "${list(
            list("AWS/RDS","ReadThroughput","DBInstanceIdentifier","data-${var.env_name}-api-gateway-ndla"),
            list(".",".",".","data-${var.env_name}-article-api-ndla"),
            list(".",".",".","data-${var.env_name}-audio-api-ndla"),
            list(".",".",".","data-${var.env_name}-draft-api-ndla"),
            list(".",".",".","data-${var.env_name}-frontpage-api-ndla"),
            list(".",".",".","data-${var.env_name}-image-api-ndla"),
            list(".",".",".","data-${var.env_name}-learningpath-api-ndla"),
            list(".",".",".","data-${var.env_name}-listing-api-ndla")
          )}"
        }
      },
      {
        type = "metric"
        x = 0
        y = 12
        width = 24
        height = 6
        properties = {
          view = "timeSeries"
          region = "eu-central-1"
          period = 300
          #stacked = 0
          metrics = "${list(
            list("AWS/EC2","CPUUtilization","AutoScalingGroupName","${var.env_name}-api-gateway"),
            list(".",".",".","${var.env_name}-article-api"),
            list(".",".",".","${var.env_name}-article-converter"),
            list(".",".",".","${var.env_name}-article-import"),
            list(".",".",".","${var.env_name}-audio-api"),
            list(".",".",".","${var.env_name}-draft-api"),
            list(".",".",".","${var.env_name}-editorial-frontend"),
            list(".",".",".","${var.env_name}-frontpage-api"),
            list(".",".",".","${var.env_name}-graphql-api"),
            list(".",".",".","${var.env_name}-image-api"),
            list(".",".",".","${var.env_name}-learningpath-api"),
            list(".",".",".","${var.env_name}-learningpath-frontend"),
            list(".",".",".","${var.env_name}-listing-api"),
            list(".",".",".","${var.env_name}-listing-frontend"),
            list(".",".",".","${var.env_name}-ndla-frontend"),
            list(".",".",".","${var.env_name}-oembed-proxy"),
            list(".",".",".","${var.env_name}-search-api"),
            list(".",".",".","${var.env_name}-proxy")
          )}"
        }
      }
    ]
  }
}

resource "aws_cloudwatch_dashboard" "main" {
  dashboard_name = "NDLA-Dashboard-${var.env_name}"
  dashboard_body = "${replace(jsonencode(local.dashboard_body), "/\"(\\d+)\"/", "$1")}"
}
