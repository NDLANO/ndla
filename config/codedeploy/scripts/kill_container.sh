#!/usr/bin/env bash

set -e

export $(cat /tmp/deploy_environment.env)
docker rm -f $COMPONENT_NAME || true
