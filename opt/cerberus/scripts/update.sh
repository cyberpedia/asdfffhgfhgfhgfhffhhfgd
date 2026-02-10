#!/usr/bin/env bash
set -euo pipefail

COMPOSE_FILE="/opt/cerberus/production/docker-compose.yml"

log() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*"; }

log "pulling latest images"
docker compose -f "$COMPOSE_FILE" pull

log "starting rolling update sequence"
for svc in backend frontend realtime; do
  log "updating $svc"
  docker compose -f "$COMPOSE_FILE" up -d --no-deps "$svc"
  sleep 3
done

log "verifying stack"
/opt/cerberus/scripts/health-check.sh

log "update completed"
