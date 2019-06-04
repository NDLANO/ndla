#!/bin/bash

# -------------------------------------------------------------
# This file is used when the repository is started from docker.
# -------------------------------------------------------------

set -e
export TERM=xterm
eval "$($NDLA_DEPLOY/scripts/bin/ndla init -)"

# Handle ssh config for all platforms
cp -R /tmp/.ssh /root/
chmod -R 700 /root/.ssh

# Handle gpg config for all platforms
cp -R /tmp/.gnupg /root/
chmod -R 700 /root/.gnupg

exec "$@"
