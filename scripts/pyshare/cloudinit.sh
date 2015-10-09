#!/bin/sh
apt-get update
echo unattended-upgrades unattended-upgrades/enable_auto_updates boolean true | debconf-set-selections
apt-get -y install  unattended-upgrades

wget -qO- https://get.docker.com | sh

usermod -aG docker ubuntu