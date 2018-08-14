#!/usr/bin/env bash

set -e

# remove old images, ignore errors
docker images -q | xargs docker rmi || true
