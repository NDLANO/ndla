#!/bin/sh
# Tunnel endpoint for `ndla dev tunnel`. Runs sshd so the laptop can open a reverse tunnel through
# `kubectl port-forward`, and exits once the laptop has been gone for IDLE_SECONDS. Exiting completes the
# Job, and Kubernetes then deletes the Job and everything it owns (Services, HTTPRoutes, TrafficPolicies).
set -eu

apk add --no-cache openssh-server >/dev/null
ssh-keygen -A >/dev/null

# OpenSSH refuses keys for locked accounts, and alpine locks root with '!'.
sed -i 's/^root:[^:]*:/root:*:/' /etc/shadow
mkdir -p /root/.ssh
printf '%s\n' "$AUTHORIZED_KEY" >/root/.ssh/authorized_keys
chmod 700 /root/.ssh
chmod 600 /root/.ssh/authorized_keys

cat >/etc/ssh/tunnel_config <<'EOF'
Port 22
PermitRootLogin prohibit-password
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
AllowTcpForwarding yes
GatewayPorts yes
X11Forwarding no
PermitTunnel no
ClientAliveInterval 10
ClientAliveCountMax 3
EOF

/usr/sbin/sshd -D -e -f /etc/ssh/tunnel_config &
sshd_pid=$!
touch /run/tunnel-ready

connected() {
  # Established (state 01) connections to port 22 (0016). The readiness probe is an exec probe, so only
  # the laptop's port-forward shows up here.
  [ "$(awk '$4 == "01" && $2 ~ /:0016$/' /proc/net/tcp /proc/net/tcp6 2>/dev/null | wc -l)" -gt 0 ]
}

started=$(date +%s)
last_seen=0
while kill -0 "$sshd_pid" 2>/dev/null; do
  now=$(date +%s)
  if connected; then
    last_seen=$now
  fi
  if [ "$last_seen" -eq 0 ]; then
    if [ $((now - started)) -ge "$FIRST_CONNECT_SECONDS" ]; then
      echo "Nobody connected within ${FIRST_CONNECT_SECONDS}s, ending the session"
      exit 0
    fi
  elif [ $((now - last_seen)) -ge "$IDLE_SECONDS" ]; then
    echo "No tunnel connection for ${IDLE_SECONDS}s, ending the session"
    exit 0
  fi
  sleep 5
done
echo "sshd stopped, ending the session"
