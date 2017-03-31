#!/usr/bin/env bash

at -M now + 2 minute <<< $'service codedeploy-agent restart'
