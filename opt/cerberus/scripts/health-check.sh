#!/usr/bin/env bash
set -euo pipefail

COMPOSE_FILE="/opt/cerberus/production/docker-compose.yml"
TIMESTAMP="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

echo "[$TIMESTAMP] cerberus health check start"
docker compose -f "$COMPOSE_FILE" ps

echo "--- container health summary ---"
docker ps --format '{{.Names}}\t{{.Status}}\t{{.RunningFor}}' | grep -E 'traefik|backend|frontend|realtime|postgres|redis|minio' || true

echo "--- endpoint probes ---"
for url in "http://localhost" "http://localhost:80"; do
  if curl -fsS --max-time 5 "$url" >/dev/null; then
    echo "OK $url"
  else
    echo "WARN $url unreachable"
  fi
done

echo "[$TIMESTAMP] cerberus health check complete"
