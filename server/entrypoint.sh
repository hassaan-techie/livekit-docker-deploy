#!/bin/sh
set -e

# Generate livekit.yaml from environment variables
# This avoids storing secrets in the GitHub repo

cat > /etc/livekit.yaml <<EOF
port: 7880
log_level: info

redis:
  address: redis:6379
  db: 0

keys:
  ${LIVEKIT_API_KEY:-app}: ${LIVEKIT_API_SECRET:-app_secret_key_change_me}

rtc:
  tcp_port: 7881
  port_range_start: 50000
  port_range_end: 60000
  use_external_ip: false
  stun_servers:
    - stun.l.google.com:19302
    - stun.cloudflare.com:3478

turn:
  enabled: false
  domain: ${TURN_DOMAIN:-}
  tls_port: 3478

room:
  auto_create: true
  enabled_codecs:
    - mime: audio/opus
    - mime: video/vp8
    - mime: video/h264
  empty_timeout: 300
  departure_timeout: 20

development: false
EOF

# Validate secret length
if [ "${#LIVEKIT_API_SECRET}" -lt 32 ]; then
  echo "WARNING: LIVEKIT_API_SECRET is less than 32 characters. LiveKit may reject this."
  echo "Generate a secure secret with: openssl rand -base64 32"
fi

exec /livekit-server --config /etc/livekit.yaml "$@"
