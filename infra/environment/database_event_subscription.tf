resource "aws_db_event_subscription" "db-event-subscription" {
  name_prefix = "rds-event-sub"
  sns_topic   = aws_sns_topic.alert-topic.arn

  source_type = "db-instance"
  source_ids = concat([
    module.article-api-postgres.db_instance_id,
    module.audio-api-postgres.db_instance_id,
    module.concept-api-postgres.db_instance_id,
    module.draft-api-postgres.db_instance_id,
    module.frontpage-api-postgres.db_instance_id,
    module.image-api-postgres.db_instance_id,
    module.learningpath-api-postgres.db_instance_id,
    module.myndla-api-postgres.db_instance_id,
    module.taxonomy-api-postgres.db_instance_id,
    module.grafana-postgres.db_instance_id,
    ],
    module.matomo[*].db_instance_id,
    module.matomo[*].metabase_db_instance_id,
    module.matomo[*].airbyte_db_instance_id,
    module.nodebb-postgres[*].db_instance_id,
    module.bookstack-mysql[*].db_instance_id,
    module.edlib-hub-postgres[*].db_instance_id,
    module.edlib-contentauthor-mariadb[*].db_instance_id,
  )


  event_categories = [
    "failover",
    "failure",
    "low storage",
    "maintenance",
    "notification",
    "recovery",
  ]

  depends_on = [aws_sns_topic_policy.alert_topic_policy]
}
