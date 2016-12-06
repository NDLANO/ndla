#!/usr/bin/env bash

set -e

export $(cat /tmp/deploy_environment.env)
export HOST_IP=$(hostname -i)

docker-compose -f /tmp/docker-compose.yml up -d

