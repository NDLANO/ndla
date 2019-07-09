locals {
  dashboard_body = {
    widgets = [
      {
        type   = "metric"
        x      = 0
        y      = 0
        width  = 12
        height = 6
        properties = {
          view = "timeSeries"
          #stacked = 0
          stat   = "Sum"
          region = "eu-central-1"
          metrics = [
            [
              "AWS/ELB",
              "RequestCount",
              "LoadBalancerName",
              "${var.env_name}-api-gateway",
            ],
            [".", ".", ".", "${var.env_name}-listing-frontend"],
            [".", ".", ".", "${var.env_name}-ndla-frontend"],
            [".", ".", ".", "${var.env_name}-proxy"],
            [".", ".", ".", "${var.env_name}-editorial-frontend"],
            [".", ".", ".", "${var.env_name}-learningpath-frontend"],
          ]
        }
      },
      {
        type   = "metric"
        x      = 0
        y      = 6
        width  = 24
        height = 6
        properties = {
          view   = "singleValue"
          region = "eu-central-1"
          metrics = [
            [
              "AWS/EC2",
              "CPUUtilization",
              "AutoScalingGroupName",
              "${var.env_name}-api-gateway",
            ],
            [".", ".", ".", "${var.env_name}-article-api"],
            [".", ".", ".", "${var.env_name}-article-converter"],
            [".", ".", ".", "${var.env_name}-article-import"],
            [".", ".", ".", "${var.env_name}-audio-api"],
            [".", ".", ".", "${var.env_name}-draft-api"],
            [".", ".", ".", "${var.env_name}-editorial-frontend"],
            [".", ".", ".", "${var.env_name}-frontpage-api"],
            [".", ".", ".", "${var.env_name}-graphql-api"],
            [".", ".", ".", "${var.env_name}-image-api"],
            [".", ".", ".", "${var.env_name}-learningpath-api"],
            [".", ".", ".", "${var.env_name}-learningpath-frontend"],
            [".", ".", ".", "${var.env_name}-listing-api"],
            [".", ".", ".", "${var.env_name}-listing-frontend"],
            [".", ".", ".", "${var.env_name}-ndla-frontend"],
            [".", ".", ".", "${var.env_name}-oembed-proxy"],
            [".", ".", ".", "${var.env_name}-search-api"],
            [".", ".", ".", "${var.env_name}-proxy"],
          ]
        }
      },
      {
        type   = "metric"
        x      = 12
        y      = 0
        width  = 6
        height = 6
        properties = {
          view = "timeSeries"
          #stacked = 0
          region = "eu-central-1"
          period = 300
          metrics = [
            [
              "AWS/ELB",
              "Latency",
              "LoadBalancerName",
              "${var.env_name}-api-gateway",
            ],
            [".", ".", ".", "${var.env_name}-article-api"],
            [".", ".", ".", "${var.env_name}-article-converter"],
            [".", ".", ".", "${var.env_name}-article-import"],
            [".", ".", ".", "${var.env_name}-audio-api"],
            [".", ".", ".", "${var.env_name}-draft-api"],
            [".", ".", ".", "${var.env_name}-editorial-frontend"],
            [".", ".", ".", "${var.env_name}-frontpage-api"],
            [".", ".", ".", "${var.env_name}-graphql-api"],
            [".", ".", ".", "${var.env_name}-image-api"],
            [".", ".", ".", "${var.env_name}-learningpath-api"],
            [".", ".", ".", "${var.env_name}-learningpath-frontend"],
            [".", ".", ".", "${var.env_name}-listing-api"],
            [".", ".", ".", "${var.env_name}-listing-frontend"],
            [".", ".", ".", "${var.env_name}-ndla-frontend"],
            [".", ".", ".", "${var.env_name}-oembed-proxy"],
            [".", ".", ".", "${var.env_name}-search-api"],
            [".", ".", ".", "${var.env_name}-proxy"],
          ]
        }
      },
      {
        type   = "metric"
        x      = 18
        y      = 0
        width  = 6
        height = 6
        properties = {
          view = "timeSeries"
          #stacked = 1
          region = "eu-central-1"
          period = 300
          metrics = [
            [
              "AWS/RDS",
              "ReadThroughput",
              "DBInstanceIdentifier",
              "data-${var.env_name}-api-gateway-ndla",
            ],
            [".", ".", ".", "data-${var.env_name}-article-api-ndla"],
            [".", ".", ".", "data-${var.env_name}-audio-api-ndla"],
            [".", ".", ".", "data-${var.env_name}-draft-api-ndla"],
            [".", ".", ".", "data-${var.env_name}-frontpage-api-ndla"],
            [".", ".", ".", "data-${var.env_name}-image-api-ndla"],
            [".", ".", ".", "data-${var.env_name}-learningpath-api-ndla"],
            [".", ".", ".", "data-${var.env_name}-listing-api-ndla"],
          ]
        }
      },
      {
        type   = "metric"
        x      = 0
        y      = 12
        width  = 24
        height = 6
        properties = {
          view   = "timeSeries"
          region = "eu-central-1"
          period = 300
          #stacked = 0
          metrics = [
            [
              "AWS/EC2",
              "CPUUtilization",
              "AutoScalingGroupName",
              "${var.env_name}-api-gateway",
            ],
            [".", ".", ".", "${var.env_name}-article-api"],
            [".", ".", ".", "${var.env_name}-article-converter"],
            [".", ".", ".", "${var.env_name}-article-import"],
            [".", ".", ".", "${var.env_name}-audio-api"],
            [".", ".", ".", "${var.env_name}-draft-api"],
            [".", ".", ".", "${var.env_name}-editorial-frontend"],
            [".", ".", ".", "${var.env_name}-frontpage-api"],
            [".", ".", ".", "${var.env_name}-graphql-api"],
            [".", ".", ".", "${var.env_name}-image-api"],
            [".", ".", ".", "${var.env_name}-learningpath-api"],
            [".", ".", ".", "${var.env_name}-learningpath-frontend"],
            [".", ".", ".", "${var.env_name}-listing-api"],
            [".", ".", ".", "${var.env_name}-listing-frontend"],
            [".", ".", ".", "${var.env_name}-ndla-frontend"],
            [".", ".", ".", "${var.env_name}-oembed-proxy"],
            [".", ".", ".", "${var.env_name}-search-api"],
            [".", ".", ".", "${var.env_name}-proxy"],
          ]
        }
      },
    ]
  }
}

resource "aws_cloudwatch_dashboard" "main" {
  dashboard_name = "NDLA-Dashboard-${var.env_name}"
  dashboard_body = replace(jsonencode(local.dashboard_body), "/\"(\\d+)\"/", "$1")
}

