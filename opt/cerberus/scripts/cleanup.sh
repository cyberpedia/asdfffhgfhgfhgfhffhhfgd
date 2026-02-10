#!/usr/bin/env bash
set -euo pipefail

echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] cleanup start"
docker image prune -af --filter "until=168h"
docker container prune -f
docker volume prune -f
find /var/log -type f -name '*.log' -size +100M -print | while read -r f; do
  : > "$f"
done

echo "cleanup complete"
