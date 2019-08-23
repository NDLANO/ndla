#!/bin/bash

cat <<EOF >> /etc/environment
NDLA_ENVIRONMENT=${env}
EOF

cat <<EOF >> /tmp/awslogs.conf
[general]
state_file = /var/awslogs/state/agent-state

[/var/log/syslog]
datetime_format = %b %d %H:%M:%S
file = /var/log/syslog
buffer_duration = 5000
log_stream_name = {hostname}
initial_position = start_of_file
log_group_name = ${env}-${component}

[/var/log/messages]
datetime_format = %b %d %H:%M:%S
file = /var/log/messages
buffer_duration = 5000
log_stream_name = {hostname}
initial_position = start_of_file
log_group_name = worker-${env}-${component}
EOF

### Install and start log shipper
curl https://s3.amazonaws.com//aws-cloudwatch/downloads/latest/awslogs-agent-setup.py -O
chmod +x ./awslogs-agent-setup.py
sudo ./awslogs-agent-setup.py -n -r eu-central-1 -c /tmp/awslogs.conf

### Start Codedeploy agent ###
sudo service codedeploy-agent start