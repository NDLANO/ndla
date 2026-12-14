#!/bin/bash

k3d cluster create ndlalocal \
  --k3s-arg "--disable=traefik@server:0" \
  --port "80:80@loadbalancer" \
  --port "443:443@loadbalancer" \
  --port "31000-31040:31000-31040@server:0"
