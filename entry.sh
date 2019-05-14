#!/bin/bash
set -e
export TERM=xterm
eval "$(/ndla/deploy/scripts/bin/ndla init -)"

# Handle ssh config for all platforms
cp -R /tmp/.ssh /root/.ssh
chmod -R 700 /root/.ssh

exec "$@"
