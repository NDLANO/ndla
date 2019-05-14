#!/bin/bash
set -e
eval "$(/ndla/deploy/scripts/bin/ndla init -)"

# Handle ssh config for all platforms
cp -R /tmp/.ssh /root/.ssh
chmod -R 700 /root/.ssh

exec "$@"
