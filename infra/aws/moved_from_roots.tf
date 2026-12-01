# State moves from when infra/roots/main wrapped this module. Remove once applied in every environment.

moved {
  from = module.environment.module.cloudwatch_alert_lambda_function
  to   = module.cloudwatch_alert_lambda_function
}

moved {
  from = module.environment.aws_sns_topic.alert-topic
  to   = aws_sns_topic.alert-topic
}

moved {
  from = module.environment.aws_sns_topic_policy.alert_topic_policy
  to   = aws_sns_topic_policy.alert_topic_policy
}

moved {
  from = module.environment.aws_sns_topic_subscription.autoscaling_lambda_function
  to   = aws_sns_topic_subscription.autoscaling_lambda_function
}

moved {
  from = module.environment.aws_lambda_permission.sns_autoscaling_permission
  to   = aws_lambda_permission.sns_autoscaling_permission
}

moved {
  from = module.environment.module.bookstack-mysql
  to   = module.bookstack-mysql
}

moved {
  from = module.environment.aws_ebs_volume.bookstack-persistent-volume
  to   = aws_ebs_volume.bookstack-persistent-volume
}

moved {
  from = module.environment.aws_route53_record.kvalitet-bookstack
  to   = aws_route53_record.kvalitet-bookstack
}

moved {
  from = module.environment.aws_cloudwatch_log_resource_policy.cloudfront_vended_logs
  to   = aws_cloudwatch_log_resource_policy.cloudfront_vended_logs
}

moved {
  from = module.environment.module.api_cloudfront
  to   = module.api_cloudfront
}

moved {
  from = module.environment.aws_route53_record.api
  to   = aws_route53_record.api
}

moved {
  from = module.environment.module.article-api-postgres
  to   = module.article-api-postgres
}

moved {
  from = module.environment.module.article-api-attachments-s3
  to   = module.article-api-attachments-s3
}

moved {
  from = module.environment.module.audio-api-postgres
  to   = module.audio-api-postgres
}

moved {
  from = module.environment.module.audio-api-s3
  to   = module.audio-api-s3
}

moved {
  from = module.environment.module.audio_api_pod_identity
  to   = module.audio_api_pod_identity
}

moved {
  from = module.environment.module.concept-api-postgres
  to   = module.concept-api-postgres
}

moved {
  from = module.environment.aws_s3_bucket.sitemaps
  to   = aws_s3_bucket.sitemaps
}

moved {
  from = module.environment.aws_s3_bucket_acl.sitemap-acl
  to   = aws_s3_bucket_acl.sitemap-acl
}

moved {
  from = module.environment.aws_s3_bucket_public_access_block.sitemaps
  to   = aws_s3_bucket_public_access_block.sitemaps
}

moved {
  from = module.environment.aws_s3_bucket_policy.sitemaps
  to   = aws_s3_bucket_policy.sitemaps
}

moved {
  from = module.environment.module.cronjob_sitemap_pod_identity
  to   = module.cronjob_sitemap_pod_identity
}

moved {
  from = module.environment.module.draft-api-postgres
  to   = module.draft-api-postgres
}

moved {
  from = module.environment.module.draft_api_pod_identity
  to   = module.draft_api_pod_identity
}

moved {
  from = module.environment.aws_route53_record.ed-env
  to   = aws_route53_record.ed-env
}

moved {
  from = module.environment.aws_bedrock_inference_profile.bedrock_inference_profile
  to   = aws_bedrock_inference_profile.bedrock_inference_profile
}

moved {
  from = module.environment.aws_bedrock_foundation_model_agreement.bedrock_model
  to   = aws_bedrock_foundation_model_agreement.bedrock_model
}

moved {
  from = module.environment.module.editorial_frontend_pod_identity
  to   = module.editorial_frontend_pod_identity
}

moved {
  from = module.environment.module.edlib-contentauthor-mariadb
  to   = module.edlib-contentauthor-mariadb
}

moved {
  from = module.environment.module.edlib-contentauthor-s3
  to   = module.edlib-contentauthor-s3
}

moved {
  from = module.environment.module.edlib_contentauthor_cloudfront
  to   = module.edlib_contentauthor_cloudfront
}

moved {
  from = module.environment.aws_route53_record.edlib_contentauthor_cdn
  to   = aws_route53_record.edlib_contentauthor_cdn
}

moved {
  from = module.environment.module.edlib_contentauthor_pod_identity
  to   = module.edlib_contentauthor_pod_identity
}

moved {
  from = module.environment.aws_route53_record.edlib-contentauthor
  to   = aws_route53_record.edlib-contentauthor
}

moved {
  from = module.environment.module.edlib-hub-postgres
  to   = module.edlib-hub-postgres
}

moved {
  from = module.environment.module.edlib-hub-s3
  to   = module.edlib-hub-s3
}

moved {
  from = module.environment.module.edlib_hub_pod_identity
  to   = module.edlib_hub_pod_identity
}

moved {
  from = module.environment.aws_route53_record.edlib-hub
  to   = aws_route53_record.edlib-hub
}

moved {
  from = module.environment.aws_route53_record.edlib-root
  to   = aws_route53_record.edlib-root
}

moved {
  from = module.environment.aws_route53_record.www-env
  to   = aws_route53_record.www-env
}

moved {
  from = module.environment.aws_route53_record.friendly-tld-env
  to   = aws_route53_record.friendly-tld-env
}

moved {
  from = module.environment.aws_route53_record.learningpath-frontend-friendly-env
  to   = aws_route53_record.learningpath-frontend-friendly-env
}

moved {
  from = module.environment.module.frontpage-api-postgres
  to   = module.frontpage-api-postgres
}

moved {
  from = module.environment.module.image-api-postgres
  to   = module.image-api-postgres
}

moved {
  from = module.environment.module.image-api-s3
  to   = module.image-api-s3
}

moved {
  from = module.environment.module.image_api_cloudfront
  to   = module.image_api_cloudfront
}

moved {
  from = module.environment.aws_route53_record.images_ndla_no_A
  to   = aws_route53_record.images_ndla_no_A
}

moved {
  from = module.environment.module.image_api_pod_identity
  to   = module.image_api_pod_identity
}

moved {
  from = module.environment.module.learningpath-api-postgres
  to   = module.learningpath-api-postgres
}

moved {
  from = module.environment.module.myndla-api-postgres
  to   = module.myndla-api-postgres
}

moved {
  from = module.environment.module.myndla_api_pod_identity
  to   = module.myndla_api_pod_identity
}

moved {
  from = module.environment.aws_cloudfront_function.frontend_restricted
  to   = aws_cloudfront_function.frontend_restricted
}

moved {
  from = module.environment.module.frontend_cloudfront
  to   = module.frontend_cloudfront
}

moved {
  from = module.environment.module.taxonomy-api-postgres
  to   = module.taxonomy-api-postgres
}

moved {
  from = module.environment.aws_db_event_subscription.db-event-subscription
  to   = aws_db_event_subscription.db-event-subscription
}

moved {
  from = module.environment.aws_route53_delegation_set.main
  to   = aws_route53_delegation_set.main
}

moved {
  from = module.environment.aws_kms_key.hosted_zone_kms_key
  to   = aws_kms_key.hosted_zone_kms_key
}

moved {
  from = module.environment.aws_route53_zone.env-ndla-no
  to   = aws_route53_zone.env-ndla-no
}

moved {
  from = module.environment.aws_route53_key_signing_key.hosted_zone_key_signing_key
  to   = aws_route53_key_signing_key.hosted_zone_key_signing_key
}

moved {
  from = module.environment.aws_route53_hosted_zone_dnssec.hosted_zone_dnssec
  to   = aws_route53_hosted_zone_dnssec.hosted_zone_dnssec
}

moved {
  from = module.environment.aws_route53_record.grafana-env-ndla-no
  to   = aws_route53_record.grafana-env-ndla-no
}

moved {
  from = module.environment.aws_route53_record.auth0_login_domain
  to   = aws_route53_record.auth0_login_domain
}

moved {
  from = module.environment.module.cert_manager_pod_identity
  to   = module.cert_manager_pod_identity
}

moved {
  from = module.environment.aws_eks_addon.kube-proxy-addon-new
  to   = aws_eks_addon.kube-proxy-addon-new
}

moved {
  from = module.environment.aws_eks_addon.coredns-addon-new
  to   = aws_eks_addon.coredns-addon-new
}

moved {
  from = module.environment.aws_eks_addon.vpc-cni-addon-new
  to   = aws_eks_addon.vpc-cni-addon-new
}

moved {
  from = module.environment.module.vpc_cni_pod_identity
  to   = module.vpc_cni_pod_identity
}

moved {
  from = module.environment.aws_eks_addon.eks-pod-identity-agent
  to   = aws_eks_addon.eks-pod-identity-agent
}

moved {
  from = module.environment.aws_eks_addon.ebs-csi-driver-addon-new
  to   = aws_eks_addon.ebs-csi-driver-addon-new
}

moved {
  from = module.environment.module.ebs_csi_driver_pod_identity
  to   = module.ebs_csi_driver_pod_identity
}

moved {
  from = module.environment.aws_eks_addon.efs_csi_driver
  to   = aws_eks_addon.efs_csi_driver
}

moved {
  from = module.environment.module.efs_csi_controller_pod_identity
  to   = module.efs_csi_controller_pod_identity
}

moved {
  from = module.environment.module.aws_load_balancer_controller_pod_identity
  to   = module.aws_load_balancer_controller_pod_identity
}

moved {
  from = module.environment.module.efs_csi_node_pod_identity
  to   = module.efs_csi_node_pod_identity
}

moved {
  from = module.environment.aws_ses_domain_identity.domain
  to   = aws_ses_domain_identity.domain
}

moved {
  from = module.environment.aws_route53_record.ses_verification
  to   = aws_route53_record.ses_verification
}

moved {
  from = module.environment.aws_ses_domain_identity_verification.verify
  to   = aws_ses_domain_identity_verification.verify
}

moved {
  from = module.environment.aws_ses_domain_dkim.dkim
  to   = aws_ses_domain_dkim.dkim
}

moved {
  from = module.environment.aws_route53_record.dkim
  to   = aws_route53_record.dkim
}

moved {
  from = module.environment.aws_ses_domain_mail_from.mail_from
  to   = aws_ses_domain_mail_from.mail_from
}

moved {
  from = module.environment.aws_route53_record.mail_from_mx
  to   = aws_route53_record.mail_from_mx
}

moved {
  from = module.environment.aws_route53_record.mail_from_spf
  to   = aws_route53_record.mail_from_spf
}

moved {
  from = module.environment.aws_route53_record.txt-dns-record
  to   = aws_route53_record.txt-dns-record
}

moved {
  from = module.environment.aws_route53_record.dmarc
  to   = aws_route53_record.dmarc
}

moved {
  from = module.environment.module.fluent_bit_pod_identity
  to   = module.fluent_bit_pod_identity
}

moved {
  from = module.environment.aws_cloudwatch_log_group.log_group
  to   = aws_cloudwatch_log_group.log_group
}

moved {
  from = module.environment.aws_cloudwatch_log_metric_filter.warn_metric_filter
  to   = aws_cloudwatch_log_metric_filter.warn_metric_filter
}

moved {
  from = module.environment.aws_cloudwatch_log_metric_filter.error_metric_filter
  to   = aws_cloudwatch_log_metric_filter.error_metric_filter
}

moved {
  from = module.environment.aws_iam_service_linked_role.es
  to   = aws_iam_service_linked_role.es
}

moved {
  from = module.environment.module.vpc
  to   = module.vpc
}

moved {
  from = module.environment.module.vpc_endpoints
  to   = module.vpc_endpoints
}

moved {
  from = module.environment.module.eks_cluster
  to   = module.eks_cluster
}

moved {
  from = module.environment.module.karpenter
  to   = module.karpenter
}

moved {
  from = module.environment.aws_security_group.worker_group_sg
  to   = aws_security_group.worker_group_sg
}

moved {
  from = module.environment.aws_vpc_security_group_ingress_rule.worker_group_ingress_rule
  to   = aws_vpc_security_group_ingress_rule.worker_group_ingress_rule
}

moved {
  from = module.environment.aws_vpc_security_group_egress_rule.worker_group_egress_rule
  to   = aws_vpc_security_group_egress_rule.worker_group_egress_rule
}

moved {
  from = module.environment.aws_security_group.node_group_sg
  to   = aws_security_group.node_group_sg
}

moved {
  from = module.environment.aws_vpc_security_group_egress_rule.node_group_egress_rule
  to   = aws_vpc_security_group_egress_rule.node_group_egress_rule
}

moved {
  from = module.environment.aws_vpc_security_group_ingress_rule.cluster_control_plane_worker_ingress_rule
  to   = aws_vpc_security_group_ingress_rule.cluster_control_plane_worker_ingress_rule
}

moved {
  from = module.environment.aws_vpc_security_group_ingress_rule.worker_node_ingress_rule
  to   = aws_vpc_security_group_ingress_rule.worker_node_ingress_rule
}

moved {
  from = module.environment.aws_vpc_security_group_ingress_rule.node_worker_ingress_rule
  to   = aws_vpc_security_group_ingress_rule.node_worker_ingress_rule
}

moved {
  from = module.environment.aws_vpc_security_group_ingress_rule.worker_cluster_control_plane_rule
  to   = aws_vpc_security_group_ingress_rule.worker_cluster_control_plane_rule
}

moved {
  from = module.environment.module.matomo_ai_chatbot_lambda
  to   = module.matomo_ai_chatbot_lambda
}

moved {
  from = module.environment.aws_sqs_queue.matomo_ai_chatbot_failed
  to   = aws_sqs_queue.matomo_ai_chatbot_failed
}

moved {
  from = module.environment.aws_lambda_permission.matomo_ai_chatbot_cloudwatch_logs
  to   = aws_lambda_permission.matomo_ai_chatbot_cloudwatch_logs
}

moved {
  from = module.environment.aws_cloudwatch_log_subscription_filter.matomo_ai_chatbot
  to   = aws_cloudwatch_log_subscription_filter.matomo_ai_chatbot
}

moved {
  from = module.environment.module.matomo
  to   = module.matomo
}

moved {
  from = module.environment.aws_route53_record.tall-env
  to   = aws_route53_record.tall-env
}

moved {
  from = module.environment.aws_route53_record.metabase
  to   = aws_route53_record.metabase
}

moved {
  from = module.environment.aws_route53_record.airbyte
  to   = aws_route53_record.airbyte
}

moved {
  from = module.environment.aws_s3_bucket.airbyte-storage-s3
  to   = aws_s3_bucket.airbyte-storage-s3
}

moved {
  from = module.environment.module.airbyte_pod_identity
  to   = module.airbyte_pod_identity
}

moved {
  from = module.environment.aws_ebs_volume.edlib_meilisearch
  to   = aws_ebs_volume.edlib_meilisearch
}

moved {
  from = module.environment.random_password.edlib_meilisearch_master_key
  to   = random_password.edlib_meilisearch_master_key
}

moved {
  from = module.environment.aws_secretsmanager_secret.edlib_meilisearch_master_key
  to   = aws_secretsmanager_secret.edlib_meilisearch_master_key
}

moved {
  from = module.environment.aws_secretsmanager_secret_version.edlib_meilisearch_master_key
  to   = aws_secretsmanager_secret_version.edlib_meilisearch_master_key
}

moved {
  from = module.environment.aws_ebs_volume.prometheus_volume
  to   = aws_ebs_volume.prometheus_volume
}

moved {
  from = module.environment.module.grafana-postgres
  to   = module.grafana-postgres
}

moved {
  from = module.environment.module.grafana_pod_identity
  to   = module.grafana_pod_identity
}

moved {
  from = module.environment.aws_route53_record.arena
  to   = aws_route53_record.arena
}

moved {
  from = module.environment.module.nodebb-postgres
  to   = module.nodebb-postgres
}

moved {
  from = module.environment.aws_efs_file_system.nodebb-uploads
  to   = aws_efs_file_system.nodebb-uploads
}

moved {
  from = module.environment.aws_efs_mount_target.efs-mount-targets
  to   = aws_efs_mount_target.efs-mount-targets
}

moved {
  from = module.environment.aws_efs_access_point.efs-access-point-nodebb
  to   = aws_efs_access_point.efs-access-point-nodebb
}

moved {
  from = module.environment.aws_security_group.efs_sg
  to   = aws_security_group.efs_sg
}

moved {
  from = module.environment.aws_elasticache_subnet_group.nodebb_valkey_subnet
  to   = aws_elasticache_subnet_group.nodebb_valkey_subnet
}

moved {
  from = module.environment.aws_elasticache_replication_group.nodebb_valkey
  to   = aws_elasticache_replication_group.nodebb_valkey
}

moved {
  from = module.environment.module.static-host-with-ftp
  to   = module.static-host-with-ftp
}

moved {
  from = module.environment.aws_s3_bucket.tempo_s3_bucket
  to   = aws_s3_bucket.tempo_s3_bucket
}

moved {
  from = module.environment.aws_s3_bucket_public_access_block.tempo-s3-public-access-block
  to   = aws_s3_bucket_public_access_block.tempo-s3-public-access-block
}

moved {
  from = module.environment.aws_s3_bucket_lifecycle_configuration.tempo-s3-lifecycle
  to   = aws_s3_bucket_lifecycle_configuration.tempo-s3-lifecycle
}

moved {
  from = module.environment.module.tempo_pod_identity
  to   = module.tempo_pod_identity
}

moved {
  from = module.environment.aws_s3_bucket.transcription_s3_bucket
  to   = aws_s3_bucket.transcription_s3_bucket
}

moved {
  from = module.environment.aws_s3_bucket_public_access_block.transcriptions-s3-public-access-block
  to   = aws_s3_bucket_public_access_block.transcriptions-s3-public-access-block
}

moved {
  from = module.environment.aws_elasticache_subnet_group.backend_valkey_subnet
  to   = aws_elasticache_subnet_group.backend_valkey_subnet
}

moved {
  from = module.environment.aws_elasticache_replication_group.backend_valkey
  to   = aws_elasticache_replication_group.backend_valkey
}

moved {
  from = module.environment.aws_elasticache_subnet_group.edlib_valkey_subnet
  to   = aws_elasticache_subnet_group.edlib_valkey_subnet
}

moved {
  from = module.environment.aws_elasticache_replication_group.edlib_valkey
  to   = aws_elasticache_replication_group.edlib_valkey
}
