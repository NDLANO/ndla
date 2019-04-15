#!/bin/bash
set -e
eval "$(/ndla/deploy/scripts/bin/ndla init -)"

exec "$@"
