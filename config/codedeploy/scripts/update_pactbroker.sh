#!/usr/bin/env bash

export $(cat /tmp/deploy_environment.env)

PACT_BROKER_SECRETS=$(aws s3 cp s3://${NDLA_ENVIRONMENT}.secrets.ndla/pact-broker.secrets -)
PACT_BROKER_URL=$(echo $PACT_BROKER_SECRETS | jq -r .PACT_BROKER_URL)
PACT_BROKER_USERNAME=$(echo $PACT_BROKER_SECRETS | jq -r .PACT_BROKER_USERNAME)
PACT_BROKER_PASSWORD=$(echo $PACT_BROKER_SECRETS | jq -r .PACT_BROKER_PASSWORD)

curl -iXPUT \
    --header 'Content-Type: application/json' \
    --user $PACT_BROKER_USERNAME:$PACT_BROKER_PASSWORD \
    ${PACT_BROKER_URL}/pacticipants/${COMPONENT_NAME}/versions/${TAG}/tags/${NDLA_ENVIRONMENT} || true
