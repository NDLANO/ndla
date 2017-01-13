#!/bin/bash

cat <<EOF >> /etc/environment
NDLA_ENVIRONMENT=${env}
EOF


### Start Codedeploy agent ###
sudo service codedeploy-agent start